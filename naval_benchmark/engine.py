"""Configuration, partition extraction, training-only transformation and evaluation."""
import hashlib
import json
import math
import platform
import subprocess
import time
from importlib.metadata import distributions
from pathlib import Path
from typing import Protocol

from naval_data import PREDICTOR_NAMES, load_dataset
from naval_data.schema import OFFICIAL_SHA256
from naval_data.splits import PROTOCOL_VERSION, validate_manifest
from .metrics import metrics, paired, summarise

OMIT = {"Published": (), "Without constants": ("T1","P1"), "Without propeller duplicate": ("Tp",),
        "Context-aware": ("T1","P1","Tp","lp"), "Context-excluded": ("T1","P1","Tp","lp","v")}
FEATURES = {k: tuple(n for n in PREDICTOR_NAMES if n not in excluded) for k, excluded in OMIT.items()}
FIELDS = set("schema experiment dataset_sha256 protocol_version manifest_sha256 protocol fold policy preprocessing estimator parameters seed mode".split())


class Estimator(Protocol):
    identifier: str
    parameters: dict
    def fit(self, x, y): ...
    def predict(self, x): ...


def digest(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()).hexdigest()


def config_check(cfg, manifest):
    if set(cfg) != FIELDS or type(cfg["schema"]) is not int or cfg["schema"] != 1:
        raise ValueError("Invalid configuration fields/version")
    if cfg["dataset_sha256"] != OFFICIAL_SHA256 or cfg["protocol_version"] != PROTOCOL_VERSION:
        raise ValueError("Dataset or protocol mismatch")
    if cfg["manifest_sha256"] != digest(manifest) or cfg["protocol"] != manifest["protocol"]:
        raise ValueError("Manifest identity mismatch")
    if cfg["policy"] not in FEATURES or cfg["preprocessing"] not in ("identity","standardise"):
        raise ValueError("Unknown feature policy or transformation")
    if cfg["mode"] not in ("dry","validation","test") or type(cfg["seed"]) is not int or not 0 <= cfg["seed"] < 2**32:
        raise ValueError("Invalid mode or seed")
    if not all(isinstance(cfg[k], str) and cfg[k] for k in ("experiment","estimator")) or not isinstance(cfg["parameters"],dict):
        raise ValueError("Invalid estimator or experiment")
    if cfg["estimator"] in ("B0", "B1", "B2", "B3", "B4", "B5", "B6"):
        from .baselines import PREPROCESS, check_parameters
        check_parameters(cfg["estimator"], cfg["parameters"], cfg["seed"])
        if cfg["preprocessing"] != PREPROCESS[cfg["estimator"]]:
            raise ValueError("Preprocessing differs from the frozen estimator configuration")
    folds = [f for f in manifest["folds"] if f["id"] == cfg["fold"]]
    if len(folds) != 1:
        raise ValueError("Unknown fold")
    return folds[0]


class Transform:
    def __init__(self, kind):
        if kind not in ("identity","standardise"):
            raise ValueError("Unknown transformation")
        self.kind = kind

    def fit(self, rows):
        if not rows or not rows[0]:
            raise ValueError("Empty training matrix")
        self.width = len(rows[0])
        self.check(rows)
        self.mean = [0.0]*self.width
        self.scale = [1.0]*self.width
        if self.kind == "standardise":
            for i,col in enumerate(zip(*rows)):
                mean = math.fsum(col)/len(col)
                self.mean[i] = mean
                if min(col) != max(col):
                    self.scale[i] = math.sqrt(math.fsum((v-mean)**2 for v in col)/len(col))

    def check(self, rows):
        if any(len(row)!=self.width or not all(map(math.isfinite,row)) for row in rows):
            raise ValueError("Invalid matrix width or non-finite value")

    def apply(self, rows):
        self.check(rows)
        result = [tuple((v-m)/s for v,m,s in zip(row,self.mean,self.scale)) for row in rows]
        self.check(result)
        return result


def evaluate(dataset, manifest, cfg, estimator, *, authorise_test=False):
    fold = config_check(cfg,manifest)
    mode = cfg["mode"]
    if mode == "test":
        from .final import authorised_configuration
        if not authorised_configuration(cfg, authorise_test):
            raise ValueError("Final test execution is disabled pending frozen registry verification and authorisation")
    parts = fold["partitions"]
    names = FEATURES[cfg["policy"]]
    result = {"artifact_version":1,"configuration":cfg,"configuration_id":digest(cfg),
              "features":names,"counts":{k:v["row_count"] for k,v in parts.items()}}
    if mode == "dry":
        return result
    if estimator.identifier != cfg["estimator"] or estimator.parameters != cfg["parameters"]:
        raise ValueError("Estimator configuration mismatch")
    indices = [PREDICTOR_NAMES.index(n) for n in names]
    def extract(part):
        rows = [dataset.rows[i-1] for i in parts[part]["row_ids"]]
        return [[row[j] for j in indices] for row in rows], [row[-2:] for row in rows]
    train, labels = extract("train")
    transform = Transform(cfg["preprocessing"])
    start = time.perf_counter()
    transform.fit(train)
    estimator.fit(transform.apply(train),labels)
    fit_seconds = time.perf_counter()-start
    x, truth = extract(mode)
    start = time.perf_counter()
    predictions = list(estimator.predict(transform.apply(x)))
    predict_seconds = time.perf_counter()-start
    if len(predictions)!=len(x):
        raise ValueError("Prediction count mismatch")
    records = [{"id":i,"speed":dataset.rows[i-1][PREDICTOR_NAMES.index("v")],
                "actual":y,"prediction":paired(p)} for i,y,p in zip(parts[mode]["row_ids"],truth,predictions)]
    regimes = {str(v):metrics([r for r in records if r["speed"]==v]) for v in range(3,28,3)}
    result.update(records=records,aggregate=metrics(records),regimes=regimes,summary=summarise(regimes),
                  transform=vars(transform),estimator={"id":estimator.identifier,"parameters":estimator.parameters},
                  runtime={"fit_seconds":fit_seconds,"predict_seconds":predict_seconds},status="complete")
    return result


def official_inputs(path, manifest_path):
    manifest=json.loads(Path(manifest_path).read_bytes())
    validate_manifest(path,manifest)
    return load_dataset(path),manifest


def provenance():
    return {"commit":subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip(),
            "status":subprocess.check_output(["git","status","--porcelain"],text=True).strip(),
            "python":platform.python_version(),"packages":{d.metadata["Name"]:d.version for d in distributions()}}

"""Frozen-plan validation execution and selection."""
import argparse
import json
import math
import os
import secrets
import signal
import subprocess
import time
from pathlib import Path

from threadpoolctl import threadpool_limits
from naval_data import load_dataset
from naval_data.schema import OFFICIAL_SHA256
from naval_data.splits import PROTOCOLS, PROTOCOL_VERSION, generate_manifest
from .artifacts import publish
from .baselines import Baseline, GRIDS, PREPROCESS, select_candidate, selection_score
from .engine import digest, evaluate, provenance

PLAN = Path("docs/validation-plan.json")
DATA = Path("navalplantmaintenance.csv")
ROOT = Path("artifacts/m27-validation")
SEED = 316


def manifests():
    return {p: generate_manifest(DATA, p, seed=SEED if p in ("random-row", "condition-pair") else None)
            for p in PROTOCOLS}


def plan(manifests_by_protocol):
    return {"version": 1, "dataset_sha256": OFFICIAL_SHA256, "protocol_version": PROTOCOL_VERSION,
            "manifests": {p: {"sha256": digest(m), "folds": [f["id"] for f in m["folds"]]}
                          for p, m in manifests_by_protocol.items()},
            "families": GRIDS, "preprocessing": PREPROCESS, "feature_policy": "Published",
            "selection": "0.5*(MAE_kMc/0.050+MAE_kMt/0.025)",
            "tie_break": "first frozen grid candidate within 1e-12 of minimum",
            "seed": SEED, "validation_runs": 588, "final_runs": 147,
            "secondary_policies": ["Without constants", "Without propeller duplicate", "Context-aware", "Context-excluded"],
            "secondary_families": ["B2", "B4", "B5"],
            "execution": {"workers": 1, "threads": 1, "budget_seconds": 10800,
                          "budget_scope": "cumulative; interrupted invocation conservatively exhausts budget",
                          "failure": "record and stop; preserve completed records"}}


def read(path):
    with path.open(encoding="utf-8") as stream:
        return json.load(stream)


def configurations(p, m):
    for fold in m["folds"]:
        for family, candidates in GRIDS.items():
            for parameters in candidates:
                yield dict(schema=1, experiment="m27-primary", dataset_sha256=OFFICIAL_SHA256,
                           protocol_version=PROTOCOL_VERSION, manifest_sha256=digest(m), protocol=p,
                           fold=fold["id"], policy="Published", preprocessing=PREPROCESS[family],
                           estimator=family, parameters=parameters, seed=SEED, mode="validation")


def verify_record(record, cfg, manifest, dataset, environment=None):
    from .metrics import metrics
    if not isinstance(record, dict):
        raise ValueError("Invalid artifact")
    content = dict(record)
    checksum = content.pop("content_sha256", None)
    if checksum != digest(content):
        raise ValueError("Artifact checksum mismatch")
    if environment is not None and record.get("execution_identity") != environment:
        raise ValueError("Artifact execution identity mismatch")
    if (record.get("artifact_version") != 1 or not isinstance(record.get("environment"), dict)
            or not record["environment"].get("python") or not record["environment"].get("commit")
            or not isinstance(record.get("runtime"), dict)
            or any(not isinstance(record["runtime"].get(k), (int, float))
                   or not math.isfinite(record["runtime"][k]) or record["runtime"][k] < 0
                   for k in ("fit_seconds", "predict_seconds"))):
        raise ValueError("Artifact provenance or runtime is incomplete")
    if record.get("configuration_id") != digest(cfg) or record.get("configuration") != cfg or record.get("status") != "complete":
        raise ValueError("Artifact configuration or status mismatch")
    fold = next(f for f in manifest["folds"] if f["id"] == cfg["fold"])
    ids = fold["partitions"]["validation"]["row_ids"]
    rows = record.get("records", [])
    if [r["id"] for r in rows] != ids:
        raise ValueError("Artifact validation row IDs differ")
    for r in rows:
        row = dataset.rows[r["id"] - 1]
        if r["actual"] != list(row[-2:]) or r["speed"] != row[1]:
            raise ValueError("Artifact target or context mismatch")
    if metrics(rows) != record.get("aggregate"):
        raise ValueError("Artifact metrics mismatch")


class RunLock:
    """Exclusive operator lock. An abandoned lock requires manual review."""

    def __init__(self, root):
        self.path = root / "run.lock"
        self.token = secrets.token_hex(16)

    def __enter__(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("x", encoding="utf-8") as stream:
            json.dump({"pid": os.getpid(), "token": self.token}, stream)
        return self

    def __exit__(self, *args):
        if read(self.path).get("token") != self.token:
            raise RuntimeError("Lock ownership changed; preserve lock for inspection")
        self.path.unlink()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("inspect", "run", "progress", "select"))
    parser.add_argument("--registry", type=Path, default=Path("docs/selected-registry.json"))
    parser.add_argument("--revision", required=True, help="Frozen commit used for all study executions")
    args = parser.parse_args()
    ms = manifests()
    expected = plan(ms)
    if read(PLAN) != expected:
        raise ValueError("Frozen plan differs from canonical configuration")
    committed = subprocess.check_output(["git", "show", "HEAD:docs/validation-plan.json"])
    if json.loads(committed) != expected:
        raise ValueError("Frozen plan must be committed before execution")
    actual = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    if actual != args.revision:
        raise ValueError("Frozen revision mismatch")
    paths = ["naval_benchmark", "naval_data", "docs/validation-plan.json", "docs/benchmark-requirements.txt"]
    status = subprocess.check_output(["git", "status", "--porcelain", "--untracked-files=all", "--", *paths], text=True)
    if status:
        raise ValueError("Execution source contains uncommitted changes")
    env = provenance()
    identity = {"revision": actual, "python": env["python"], "packages": env["packages"]}
    dataset = load_dataset(DATA)
    configs = [(cfg, ms[p]) for p, m in ms.items() for cfg in configurations(p, m)]
    if len(configs) != expected["validation_runs"]:
        raise ValueError("Unexpected plan count")
    if args.action == "inspect":
        print(json.dumps(expected, indent=2))
        return
    if args.action in ("run", "select"):
        with RunLock(ROOT):
            execute(args, ms, expected, dataset, configs, identity)
    else:
        execute(args, ms, expected, dataset, configs, identity)


def execute(args, ms, expected, dataset, configs, identity):
    stop = False
    def interrupt(signum, frame):
        nonlocal stop
        stop = True
        print("Interrupt received; stopping after the current candidate.", flush=True)
    signal.signal(signal.SIGINT, interrupt)
    start = time.monotonic()
    budget = ROOT / "budget"
    reservations = sorted(budget.glob("*.json")) if budget.exists() else []
    consumed = 0.0
    for reservation in reservations:
        entry = read(reservation)
        if entry.get("state") != "closed":
            raise ValueError("Interrupted budget reservation; manual review required, budget cannot reset")
        if entry.get("identity") != identity or not 0 <= entry["seconds"] <= 1e9:
            raise ValueError("Invalid budget reservation")
        consumed += entry["seconds"]
    reservation = None
    if args.action == "run":
        if consumed >= 10800:
            print("Cumulative budget exhausted")
            return
        budget.mkdir(parents=True, exist_ok=True)
        reservation = budget / (str(time.time_ns()) + ".json")
        publish(reservation, {"state": "open", "identity": identity})
    completed = 0
    newly_completed = 0
    scores = {}
    with threadpool_limits(limits=1):
        for cfg, manifest in configs:
            candidate_id = digest(cfg)
            path = ROOT / "runs" / (candidate_id + ".json")
            if path.exists():
                record = read(path)
                verify_record(record, cfg, manifest, dataset, identity)
            elif args.action == "run":
                if stop or consumed + time.monotonic() - start >= 10800:
                    print("Invocation budget exhausted or interruption requested; completed artifacts retained.")
                    break
                try:
                    record = evaluate(dataset, manifest, cfg,
                                      Baseline(cfg["estimator"], cfg["parameters"], SEED))
                    record["environment"] = provenance()
                    record["execution_identity"] = identity
                    record["content_sha256"] = digest(record)
                    publish(path, record)
                    record = read(path)
                    verify_record(record, cfg, manifest, dataset, identity)
                    newly_completed += 1
                except Exception as exc:
                    publish(ROOT / "failures" / (candidate_id + "-" + str(time.time_ns()) + ".json"),
                            {"configuration": cfg, "error": repr(exc)})
                    raise
            else:
                continue
            completed += 1
            metric = record["aggregate"]["targets"]
            key = (cfg["protocol"], cfg["fold"], cfg["estimator"])
            scores.setdefault(key, []).append((cfg["parameters"],
                selection_score(metric["kMc"]["mae"], metric["kMt"]["mae"]), candidate_id))
            elapsed = time.monotonic() - start
            if args.action == "run":
                print(f"{completed}/{len(configs)} elapsed={elapsed:.1f}s "
                      f"remaining_estimate={elapsed / newly_completed * (len(configs)-completed):.1f}s"
                      if newly_completed else f"{completed}/{len(configs)} verified cached runs",
                      flush=True)
            if stop:
                break
    if reservation is not None:
        # Exclusive lock protects this atomic replacement; a crash leaves "open" and blocks resumption.
        temporary = reservation.with_suffix(".closed")
        publish(temporary, {"state": "closed", "identity": identity, "seconds": time.monotonic() - start})
        os.replace(temporary, reservation)
    print(f"Verified completed runs: {completed}/{len(configs)}")
    if args.action == "select":
        if completed != len(configs):
            raise ValueError("Incomplete validation artifacts")
        selected = {}
        for key, candidates in scores.items():
            winner = select_candidate(key[2], [c[1] for c in candidates])
            chosen = next(c for c in candidates if c[0] == winner)
            selected["/".join(key)] = {"parameters": winner, "score": chosen[1], "run": chosen[2],
                                       "candidates": candidates}
        registry = {"plan_sha256": digest(expected), "dataset_sha256": OFFICIAL_SHA256,
                    "protocol_version": PROTOCOL_VERSION, "selected": selected}
        publish(args.registry, registry)
        print("Registry canonical SHA-256:", digest(registry))


if __name__ == "__main__":
    main()

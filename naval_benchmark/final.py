"""Frozen-registry continuation of the primary study."""
import argparse
import json
import os
import subprocess
import time
from pathlib import Path

from threadpoolctl import threadpool_limits
from naval_data import load_dataset
from .artifacts import publish
from .baselines import Baseline
from .engine import digest, evaluate, provenance
from .metrics import metrics
from .validation import ROOT, RunLock, manifests, configurations, read, verify_record

ORIGIN = "7dafc9ad84d676355332c2c90bb8203519316487"
REGISTRY_SHA = "6080110211d4ff40987692d2ef4b7927ee811cf07d525f61c5bc94745ed3cf29"
REGISTRY_COMMIT = "e38bc656970415be5bccc6c1db8dfdbf7225d94f"
REGISTRY = Path("docs/selected-registry.json")
FINAL = Path("artifacts/m27-final")
_active_authority = None


def authorised_configuration(cfg, token):
    return (_active_authority is not None and token is _active_authority[0]
            and digest(cfg) == _active_authority[1])


def frozen_configurations():
    registry = read(REGISTRY)
    if digest(registry) != REGISTRY_SHA:
        raise ValueError("Frozen registry checksum mismatch")
    frozen = json.loads(subprocess.check_output(["git", "show", f"{REGISTRY_COMMIT}:docs/selected-registry.json"]))
    if frozen != registry or len(registry["selected"]) != 147:
        raise ValueError("Frozen registry mismatch")
    result = []
    for protocol, manifest in manifests().items():
        for cfg in configurations(protocol, manifest):
            selected = registry["selected"]["/".join((protocol, cfg["fold"], cfg["estimator"]))]
            if cfg["parameters"] == selected["parameters"]:
                result.append(cfg | {"mode": "test"})
    if len(result) != 147:
        raise ValueError("Selected configurations incomplete")
    return result


def validate_result(record, cfg, identity, dataset, manifest):
    content = dict(record)
    checksum = content.pop("content_sha256", None)
    if checksum != digest(content) or record.get("continuation") != identity:
        raise ValueError("Final artifact identity mismatch")
    if record.get("configuration") != cfg or record.get("status") != "complete":
        raise ValueError("Final artifact configuration mismatch")
    fold = next(f for f in manifest["folds"] if f["id"] == cfg["fold"])
    if [r["id"] for r in record["records"]] != fold["partitions"]["test"]["row_ids"]:
        raise ValueError("Final artifact row mismatch")
    for row in record["records"]:
        if row["actual"] != list(dataset.rows[row["id"]-1][-2:]):
            raise ValueError("Final target mismatch")
    if metrics(record["records"]) != record["aggregate"]:
        raise ValueError("Final metric mismatch")


def main():
    global _active_authority
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("run", "verify"))
    parser.add_argument("--revision", required=True)
    args = parser.parse_args()
    env = provenance()
    if env["commit"] != args.revision:
        raise ValueError("Final revision differs from HEAD")
    subprocess.run(["git", "merge-base", "--is-ancestor", REGISTRY_COMMIT, args.revision], check=True)
    subprocess.run(["git", "diff", "--exit-code", ORIGIN, args.revision, "--",
                    "naval_data", "naval_benchmark/baselines.py", "naval_benchmark/metrics.py",
                    "docs/experimental-protocol.md", "docs/validation-plan.json",
                    "docs/benchmark-requirements.txt"], check=True)
    paths = ["naval_benchmark", "naval_data", "docs/validation-plan.json",
             "docs/selected-registry.json", "docs/benchmark-requirements.txt"]
    if subprocess.check_output(["git", "status", "--porcelain", "--untracked-files=all", "--", *paths]):
        raise ValueError("Execution sources are uncommitted")
    ms = manifests()
    data = load_dataset("navalplantmaintenance.csv")
    configs = frozen_configurations()
    identity = {"validation_revision": ORIGIN, "registry": REGISTRY_SHA,
                "final_revision": args.revision, "python": env["python"], "packages": env["packages"]}
    origin_identity = {"revision": ORIGIN, "python": env["python"], "packages": env["packages"]}
    with RunLock(ROOT):
        for protocol, manifest in ms.items():
            for cfg in configurations(protocol, manifest):
                verify_record(read(ROOT/"runs"/(digest(cfg)+".json")), cfg, manifest, data, origin_identity)
        if not (FINAL/"continuation.json").exists():
            publish(FINAL/"continuation.json", identity)
        if read(FINAL/"continuation.json") != identity:
            raise ValueError("Continuation identity differs")
        consumed = 0.
        for path in (ROOT/"budget").glob("*.json"):
            entry = read(path)
            if entry["state"] != "closed" or entry["identity"] != origin_identity:
                raise ValueError("Original budget identity differs")
            consumed += entry["seconds"]
        for path in (FINAL/"budget").glob("*.json"):
            entry = read(path)
            if entry["state"] != "closed" or entry["identity"] != identity:
                raise ValueError("Interrupted or incompatible continuation budget")
            consumed += entry["seconds"]
        start = time.monotonic()
        reservation = None
        if args.action == "run":
            if consumed >= 10800:
                raise ValueError("Cumulative budget exhausted")
            reservation = FINAL/"budget"/(str(time.time_ns())+".json")
            publish(reservation, {"state": "open", "identity": identity})
        with threadpool_limits(limits=1):
            for index, cfg in enumerate(configs, 1):
                path = FINAL/"runs"/(digest(cfg)+".json")
                if path.exists():
                    record = read(path)
                elif args.action == "verify":
                    raise ValueError("Missing final artifact")
                else:
                    if consumed + time.monotonic()-start >= 10800:
                        raise ValueError("Cumulative budget exhausted")
                    token = object()
                    _active_authority = (token, digest(cfg))
                    try:
                        record = evaluate(data, ms[cfg["protocol"]], cfg,
                                          Baseline(cfg["estimator"], cfg["parameters"], cfg["seed"]),
                                          authorise_test=token)
                    finally:
                        _active_authority = None
                    record["continuation"] = identity
                    record["environment"] = env
                    record["content_sha256"] = digest(record)
                    publish(path, record)
                    record = read(path)
                validate_result(record, cfg, identity, data, ms[cfg["protocol"]])
                print(f"Final {index}/147 verified, elapsed={time.monotonic()-start:.1f}s", flush=True)
        if reservation:
            temporary = reservation.with_suffix(".closed")
            publish(temporary, {"state": "closed", "identity": identity,
                                "seconds": time.monotonic()-start})
            os.replace(temporary, reservation)
        print(f"Total charged seconds: {consumed + (time.monotonic()-start if reservation else 0):.6f}")


if __name__ == "__main__":
    from naval_benchmark.final import main as imported_main
    imported_main()

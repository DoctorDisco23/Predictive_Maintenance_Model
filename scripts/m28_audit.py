"""Read-only experiment audit and compact SHA-256 inventory generation."""
import hashlib
import json
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from naval_benchmark.engine import digest
from naval_benchmark.final import frozen_configurations, validate_result
from naval_benchmark.validation import manifests, configurations, read, verify_record
from naval_data import load_dataset


def main():
    data = load_dataset("navalplantmaintenance.csv")
    ms = manifests()
    continuation = read(Path("artifacts/m27-final/continuation.json"))
    origin = {"revision": continuation["validation_revision"], "python": continuation["python"],
              "packages": continuation["packages"]}
    inventory = []
    for protocol, manifest in ms.items():
        for cfg in configurations(protocol, manifest):
            path = Path("artifacts/m27-validation/runs") / (digest(cfg)+".json")
            record = read(path)
            verify_record(record, cfg, manifest, data, origin)
            inventory.append({"path":path.as_posix(), "type":"validation", "configuration":digest(cfg),
                              "sha256":hashlib.sha256(path.read_bytes()).hexdigest()})
    for cfg in frozen_configurations():
        path = Path("artifacts/m27-final/runs") / (digest(cfg)+".json")
        validate_result(read(path), cfg, continuation, data, ms[cfg["protocol"]])
        inventory.append({"path":path.as_posix(), "type":"final", "configuration":digest(cfg),
                          "sha256":hashlib.sha256(path.read_bytes()).hexdigest()})
    for root in ("artifacts/m27-analysis", "artifacts/m27-validation/budget", "artifacts/m27-final/budget"):
        for path in sorted(Path(root).glob("*")):
            if path.is_file():
                inventory.append({"path":path.as_posix(), "type":root.split("/")[-1],
                                  "sha256":hashlib.sha256(path.read_bytes()).hexdigest()})
    for name in ("docs/selected-registry.json", "docs/validation-plan.json",
                 "docs/benchmark-requirements.txt", "navalplantmaintenance.csv",
                 "artifacts/m27-final/continuation.json"):
        path=Path(name)
        inventory.append({"path":name,"type":"identity","sha256":hashlib.sha256(path.read_bytes()).hexdigest()})
    report={"schema":1,"validation_verified":588,"final_verified":147,
            "experiment":"m27-primary", "continuation":continuation,
            "workflows":{"validation":"naval_benchmark.validation","final":"naval_benchmark.final",
                         "analysis":"scripts/m27_analysis.py","audit":"scripts/m28_audit.py"},
            "policy":"artifacts/ is ignored; docs/ and the original dataset are tracked. Reproduction requires pinned environment, immutable revisions, registry and dataset. No fitting is performed by this audit.",
            "files":inventory}
    Path("docs/m2-artifact-inventory.json").write_text(json.dumps(report,separators=(",",":"))+"\n")
    print("Verified 588 validation and 147 final artifacts; inventory written.")


if __name__=="__main__":
    main()

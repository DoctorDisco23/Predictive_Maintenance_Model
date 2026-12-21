"""Package the explicitly scoped closure without changing Git or old artifacts.

Python standard library only. Run after documentation export:
  .venv/validation/Scripts/python.exe -B scripts/prepare_final_release.py
Optional first argument is a NEW output directory (default outputs/final-release-v1).
"""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[1]


def main():
    target = ROOT / (sys.argv[1] if len(sys.argv) > 1 else "outputs/final-release-v1")
    target = target.resolve()
    if not target.is_relative_to(ROOT) or target.exists():
        raise SystemExit("Output must be a NEW directory inside the repository.")
    tracked = subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT).decode().split("\0")
    files = {ROOT / name for name in tracked if name}
    for directory in ("matlab/final_demo", "docs/final", "output/pdf"):
        files.update(p for p in (ROOT / directory).rglob("*") if p.is_file())
    files.update(ROOT / name for name in (
        "scripts/export_final_report.py", "scripts/prepare_final_release.py"))
    files = sorted(files)
    missing = [str(p) for p in files if not p.is_file()]
    if missing:
        raise SystemExit(f"Missing release inputs: {missing}")
    manifest = {p.relative_to(ROOT).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
                for p in files}
    target.mkdir(parents=True)
    archive = target / "marine-propulsion-computational-study-v1.0.0.zip"
    with zipfile.ZipFile(archive, "x", zipfile.ZIP_DEFLATED) as z:
        for p in files:
            z.write(p, p.relative_to(ROOT).as_posix())
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None
        assert all(hashlib.sha256(z.read(name)).hexdigest() == digest
                   for name, digest in manifest.items())
    evidence = {"base_revision": subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=ROOT).decode().strip(),
        "archive": archive.name, "archive_sha256": hashlib.sha256(archive.read_bytes()).hexdigest(),
        "file_count": len(manifest), "files": manifest,
        "scope": "working-tree release candidate; not a commit or published release"}
    (target / "manifest.json").write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8")
    print(f"Verified {len(manifest)} archived files: {archive}")


if __name__ == "__main__":
    main()

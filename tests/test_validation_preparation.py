import pytest
from naval_benchmark.validation import configurations, plan, verify_record
from naval_benchmark.engine import evaluate
from naval_data.splits import generate_manifest
from pathlib import Path


def test_frozen_plan_counts():
    data = Path(__file__).resolve().parents[1] / "navalplantmaintenance.csv"
    protocols = ("random-row", "operating-point", "condition-pair", "blocked-region")
    manifests = {p: generate_manifest(data, p, seed=316 if p in ("random-row", "condition-pair") else None)
                 for p in protocols}
    frozen = plan(manifests)
    assert sum(len(list(configurations(p, m))) for p, m in manifests.items()) == 588
    assert frozen["validation_runs"] == 588
    assert all(c["mode"] == "validation" for p, m in manifests.items() for c in configurations(p, m))


def test_final_test_disabled_even_with_flag():
    from test_benchmark import fixture, Spy
    data, manifest, cfg = fixture()
    cfg["mode"] = "test"
    with pytest.raises(ValueError, match="disabled"):
        evaluate(data, manifest, cfg, Spy(), authorise_test=True)


def test_invalid_record_rejected():
    with pytest.raises(ValueError, match="checksum"):
        verify_record({}, {}, {}, None)


def test_exclusive_lock_and_recovery(tmp_path):
    from naval_benchmark.validation import RunLock
    with RunLock(tmp_path):
        with pytest.raises(FileExistsError):
            with RunLock(tmp_path):
                pass
    with RunLock(tmp_path):
        assert (tmp_path / "run.lock").exists()
    assert not (tmp_path / "run.lock").exists()


def test_lock_ownership_failure_preserves_file(tmp_path):
    from naval_benchmark.validation import RunLock
    import json
    with pytest.raises(RuntimeError, match="ownership"):
        with RunLock(tmp_path):
            (tmp_path / "run.lock").write_text(json.dumps({"token": "other"}))
    assert (tmp_path / "run.lock").exists()


def test_artifact_publication_no_overwrite(tmp_path):
    from naval_benchmark.artifacts import publish
    path = tmp_path / "result.json"
    publish(path, {"a": 1})
    with pytest.raises(FileExistsError):
        publish(path, {"a": 2})
    assert '"a":1' in path.read_text()


def test_corruption_and_mismatched_configuration():
    from naval_benchmark.engine import digest
    record = {"artifact_version": 1, "environment": {"python": "3", "commit": "abc"},
              "runtime": {"fit_seconds": 0, "predict_seconds": 0},
              "configuration_id": "wrong", "configuration": {}, "status": "complete"}
    record["content_sha256"] = digest(record)
    with pytest.raises(ValueError, match="configuration"):
        verify_record(record, {"fold": "a"}, {}, None)
    record["status"] = "changed"
    with pytest.raises(ValueError, match="checksum"):
        verify_record(record, {}, {}, None)


def test_interruption_keeps_lock_safe(tmp_path):
    from naval_benchmark.validation import RunLock
    with pytest.raises(KeyboardInterrupt):
        with RunLock(tmp_path):
            raise KeyboardInterrupt()
    assert not (tmp_path / "run.lock").exists()
    with RunLock(tmp_path):
        assert (tmp_path / "run.lock").exists()


@pytest.fixture
def execution_fixture(tmp_path, monkeypatch):
    from types import SimpleNamespace
    import naval_benchmark.validation as v
    from test_benchmark import fixture, Spy
    data, manifest, cfg = fixture()
    identity = {"revision": "abc", "python": "3", "packages": {"pytest": "test"}}
    monkeypatch.setattr(v, "ROOT", tmp_path)
    monkeypatch.setattr(v, "Baseline", lambda *args: Spy())
    monkeypatch.setattr(v, "provenance", lambda: {"python": "3", "commit": "abc"})
    clock = [0.]
    monkeypatch.setattr(v.time, "monotonic", lambda: clock[0])
    args = SimpleNamespace(action="run", registry=tmp_path / "registry.json")
    return v, args, data, manifest, cfg, identity, clock


def test_execute_resume_keeps_environment_and_skips_completed(execution_fixture, monkeypatch):
    v, args, data, manifest, cfg, identity, clock = execution_fixture
    v.execute(args, {}, {}, data, [(cfg, manifest)], identity)
    artifact = v.read(v.ROOT / "runs" / (v.digest(cfg) + ".json"))
    assert artifact["execution_identity"] == identity
    monkeypatch.setattr(v, "Baseline", lambda *args: pytest.fail("Completed candidate refitted"))
    clock[0] = 10
    v.execute(args, {}, {}, data, [(cfg, manifest)], identity)
    assert len(list((v.ROOT / "runs").glob("*.json"))) == 1
    with pytest.raises(ValueError, match="Invalid budget reservation"):
        v.execute(args, {}, {}, data, [(cfg, manifest)], identity | {"revision": "other"})


def test_cumulative_budget_exhausted_before_fit(execution_fixture, monkeypatch, capsys):
    v, args, data, manifest, cfg, identity, clock = execution_fixture
    v.publish(v.ROOT / "budget" / "1.json",
              {"state": "closed", "identity": identity, "seconds": 10799})
    ticks = iter([0., 2., 3.])
    monkeypatch.setattr(v.time, "monotonic", lambda: next(ticks))
    monkeypatch.setattr(v, "Baseline", lambda *args: pytest.fail("Budget exhausted"))
    v.execute(args, {}, {}, data, [(cfg, manifest)], identity)
    assert "budget exhausted" in capsys.readouterr().out
    monkeypatch.setattr(v.time, "monotonic", lambda: 0.)
    v.execute(args, {}, {}, data, [(cfg, manifest)], identity)
    assert not (v.ROOT / "runs").exists()


def test_interrupted_reservation_blocks_restart(execution_fixture, monkeypatch):
    v, args, data, manifest, cfg, identity, clock = execution_fixture
    monkeypatch.setattr(v, "evaluate", lambda *args, **kwargs: (_ for _ in ()).throw(KeyboardInterrupt()))
    with pytest.raises(KeyboardInterrupt):
        v.execute(args, {}, {}, data, [(cfg, manifest)], identity)
    with pytest.raises(ValueError, match="Interrupted budget"):
        v.execute(args, {}, {}, data, [(cfg, manifest)], identity)


def test_rehashed_incompatible_artifact_rejected(execution_fixture):
    v, args, data, manifest, cfg, identity, clock = execution_fixture
    v.execute(args, {}, {}, data, [(cfg, manifest)], identity)
    path = v.ROOT / "runs" / (v.digest(cfg) + ".json")
    record = v.read(path)
    record["execution_identity"] = identity | {"packages": {"different": "1"}}
    record.pop("content_sha256")
    record["content_sha256"] = v.digest(record)
    with pytest.raises(ValueError, match="execution identity"):
        v.verify_record(record, cfg, manifest, data, identity)

import pytest
from naval_benchmark import final
from naval_benchmark.engine import digest


def test_final_authorisation_is_configuration_specific(monkeypatch):
    cfg = {"mode": "test", "seed": 316}
    monkeypatch.setattr(final, "frozen_configurations", lambda: [cfg])
    token = object()
    monkeypatch.setattr(final, "_active_authority", (token, digest(cfg)))
    assert final.authorised_configuration(cfg, token)
    assert not final.authorised_configuration(cfg, True)
    assert not final.authorised_configuration(cfg | {"seed": 1}, token)
    assert not final.authorised_configuration(cfg, {"registry": final.REGISTRY_SHA})


def test_final_artifact_rejects_identity_and_checksum():
    record = {"continuation": {"revision": "wrong"}}
    record["content_sha256"] = digest(record)
    with pytest.raises(ValueError, match="identity"):
        final.validate_result(record, {}, {"revision": "correct"}, None, None)
    record["continuation"] = {}
    with pytest.raises(ValueError, match="identity"):
        final.validate_result(record, {}, {}, None, None)


def test_module_entrypoint_uses_canonical_module(monkeypatch):
    import runpy
    called = []
    monkeypatch.setattr(final, "main", lambda: called.append(True))
    runpy.run_module("naval_benchmark.final", run_name="__main__")
    assert called == [True]

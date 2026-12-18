from types import SimpleNamespace
import json
import pytest
from naval_data import PREDICTOR_NAMES
from naval_data.schema import OFFICIAL_SHA256
from naval_benchmark.engine import FEATURES, Transform, digest, evaluate, config_check
from naval_benchmark.metrics import metrics, summarise


def fixture():
    parts={name:{"row_ids":ids,"row_count":len(ids)} for name,ids in
           {"train":[1,2],"validation":[3],"test":[4],"unused":[]}.items()}
    manifest={"protocol":"fixture","folds":[{"id":"a","partitions":parts}]}
    cfg=dict(schema=1,experiment="fixture",dataset_sha256=OFFICIAL_SHA256,protocol_version="1.0.0",
             manifest_sha256=digest(manifest),protocol="fixture",fold="a",policy="Published",
             preprocessing="standardise",estimator="spy",parameters={},seed=316,mode="validation")
    rows=[(float(i),)*16+(0.95+i/1000,0.975+i/1000) for i in (1,3,5,7)]
    return SimpleNamespace(rows=rows),manifest,cfg


class Spy:
    identifier="spy"
    parameters={}
    def fit(self,x,y):
        assert x==[(-1.,)*16,(1.,)*16]
        assert y==[(0.951,0.976),(0.953,0.978)]
    def predict(self,x):
        assert x==[(3.,)*16]
        return [(0.954,0.98)]


def test_synthetic_isolation():
    data,m,c=fixture()
    result=evaluate(data,m,c,Spy())
    assert result["transform"]["mean"]==[2.]*16
    assert json.loads(json.dumps(result))["records"][0]["id"]==3
    c["mode"]="test"
    with pytest.raises(ValueError,match="authorisation"):
        evaluate(data,m,c,Spy())


def test_features():
    for policy, removed in zip(FEATURES,[(),("P1","T1"),("Tp",),("Tp","T1","P1","lp"),("Tp","T1","P1","v","lp")]):
        assert FEATURES[policy]==tuple(n for n in PREDICTOR_NAMES if n not in removed)


def test_transform():
    t=Transform("standardise")
    t.fit([[2],[2]])
    assert t.apply([[3]])==[(1.,)]
    for bad in ([[3,4]],[[float("nan")]]):
        with pytest.raises(ValueError):
            t.apply(bad)


def test_metrics():
    records=[{"actual":[0.95,1],"prediction":[0.951,1.001]},
             {"actual":[0.952,1],"prediction":[0.949,1]}]
    r=metrics(records)
    c=r["targets"]["kMc"]
    assert [c[k] for k in ("mae","rmse","bias","max_abs","r2","normalised_mae","mean_steps","max_steps")]==pytest.approx(
        [.002,(.000005)**.5,-.001,.003,-4,.04,2,3])
    assert r["joint_success"]==.5
    assert r["targets"]["kMt"]["r2"] is None
    assert c["out_of_range"]==1
    empty=metrics([])
    assert empty["joint_success"] is None
    assert summarise({"full":r,"empty":empty})["kMc/mae"]["groups"]==1


@pytest.mark.parametrize("prediction",[[.95],[.95,float("inf")]])
def test_invalid_predictions(prediction):
    with pytest.raises(ValueError):
        metrics([{"actual":[.95,1],"prediction":prediction}])


def test_configuration():
    _,m,c=fixture()
    assert digest(c)==digest(dict(reversed(list(c.items()))))
    for change in ({"extra":0},{"mode":"oops"},{"fold":"x"},{"seed":True},{"manifest_sha256":"x"}):
        with pytest.raises(ValueError):
            config_check(c|change,m)


def test_official_dry_run(tmp_path):
    from pathlib import Path
    from naval_data.splits import generate_manifest
    from naval_benchmark.engine import official_inputs
    path = Path(__file__).resolve().parents[1] / "navalplantmaintenance.csv"
    manifest = generate_manifest(path, "random-row", seed=316)
    disk = tmp_path / "manifest.json"
    disk.write_text(json.dumps(manifest))
    dataset, manifest = official_inputs(path, disk)
    cfg = fixture()[2] | dict(protocol="random-row", fold="row", mode="dry",
                              manifest_sha256=digest(manifest))
    assert evaluate(dataset, manifest, cfg, None)["counts"]["test"] == 1791


def test_official_dry_run(tmp_path):
    from pathlib import Path
    from naval_data.splits import generate_manifest
    from naval_benchmark.engine import official_inputs
    path = Path(__file__).resolve().parents[1] / "navalplantmaintenance.csv"
    manifest = generate_manifest(path, "random-row", seed=316)
    disk = tmp_path / "manifest.json"
    disk.write_text(json.dumps(manifest))
    dataset, manifest = official_inputs(path, disk)
    cfg = fixture()[2] | dict(protocol="random-row", fold="row", mode="dry",
                              manifest_sha256=digest(manifest))
    assert evaluate(dataset, manifest, cfg, None)["counts"]["test"] == 1791

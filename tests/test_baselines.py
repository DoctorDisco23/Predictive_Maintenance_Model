import json
import numpy as np
import pytest
from threadpoolctl import threadpool_limits
from naval_benchmark.baselines import Baseline, GRIDS


def test_selection_and_ties():
    from naval_benchmark.baselines import select_candidate, selection_score
    assert selection_score(.005, .005) == pytest.approx(.15)
    assert select_candidate("B2", [1 + 5e-13, 1, 2, 3]) == GRIDS["B2"][0]
    with pytest.raises(ValueError):
        select_candidate("B2", [float("nan")] * 4)


@pytest.mark.parametrize("family", GRIDS)
def test_baseline(family):
    x=np.arange(36,dtype=float)
    features=np.column_stack((x,x,np.ones(36)))
    targets=np.column_stack((x/1000,1-x/1000))
    predictions=[]
    with threadpool_limits(limits=1):
        for _ in range(2):
            config=json.loads(json.dumps(GRIDS[family][0]))
            estimator=Baseline(family,config,316)
            estimator.fit(features,targets)
            predictions.append(estimator.predict(features))
    actual=predictions[0]
    np.testing.assert_array_equal(actual,predictions[1])
    assert actual.shape==(36,2) and np.isfinite(actual).all()
    assert np.all(actual[:,0]<actual[:,1])
    if family=="B0":
        np.testing.assert_allclose(actual,np.tile(targets.mean(axis=0),(36,1)))
    if family=="B1":
        np.testing.assert_allclose(actual,targets,atol=1e-12)
    with pytest.raises(ValueError):
        Baseline(family,{"unexpected":1},316)


@pytest.mark.parametrize("family", GRIDS)
def test_engine_integration(family):
    from types import SimpleNamespace
    from naval_data.schema import OFFICIAL_SHA256
    from naval_data.splits import PROTOCOL_VERSION
    from naval_benchmark.engine import digest, evaluate
    from naval_benchmark.baselines import PREPROCESS

    parts = {"train": list(range(1, 31)), "validation": [31, 32], "test": [33], "unused": []}
    manifest = {"protocol": "synthetic", "folds": [{"id": "demo", "partitions": {
        name: {"row_ids": ids, "row_count": len(ids)} for name, ids in parts.items()
    }}]}
    dataset = SimpleNamespace(rows=[(i, 3) + (1,) * 14 + (.95+i/1000, 1-i/2000)
                                    for i in range(33)])
    cfg = dict(schema=1, experiment="synthetic", dataset_sha256=OFFICIAL_SHA256,
               manifest_sha256=digest(manifest), protocol_version=PROTOCOL_VERSION,
               protocol="synthetic", fold="demo", policy="Published", mode="validation",
               estimator=family, parameters=GRIDS[family][0], seed=316, preprocessing=PREPROCESS[family])
    with threadpool_limits(limits=1):
        report = evaluate(dataset, manifest, cfg, Baseline(family, cfg["parameters"], 316))
    assert [r["id"] for r in report["records"]] == [31, 32]
    assert report["aggregate"]["n"] == 2

"""Time the frozen candidate grid using synthetic inputs only."""
import json
import time
from types import SimpleNamespace
import numpy as np
from threadpoolctl import threadpool_limits

from naval_data.schema import OFFICIAL_SHA256
from naval_data.splits import PROTOCOL_VERSION
from .engine import digest, evaluate
from .baselines import Baseline, GRIDS, PREPROCESS


def measure(train_size=8400, validation_size=1800):
    rng=np.random.default_rng(316)
    n=train_size+validation_size+1
    x=rng.normal(size=(n,16))
    x[:,1]=rng.integers(1,10,size=n)*3
    x[:,0]=x[:,1]/3
    x[:,6]=x[:,5]
    x[:,8]=288
    x[:,11]=.998
    y=np.column_stack((.975+.025*np.sin(x[:,2]+x[:,3]),.9875+.0125*np.cos(x[:,4]-x[:,5])))
    dataset=SimpleNamespace(rows=np.column_stack((x,y)).tolist())
    groups={"train":list(range(1,train_size+1)), "validation":list(range(train_size+1,n)),
            "test":[n],"unused":[]}
    manifest={"protocol":"capacity","folds":[{"id":"synthetic","partitions":{
        name:{"row_ids":ids,"row_count":len(ids)} for name,ids in groups.items()}}]}
    timings={}
    with threadpool_limits(limits=1):
        for family, candidates in GRIDS.items():
            timings[family]=[]
            for params in candidates:
                cfg=dict(schema=1,experiment="synthetic-capacity",dataset_sha256=OFFICIAL_SHA256,
                         manifest_sha256=digest(manifest),protocol_version=PROTOCOL_VERSION,
                         protocol="capacity",fold="synthetic",policy="Published",mode="validation",
                         estimator=family,parameters=params,seed=316,preprocessing=PREPROCESS[family])
                start=time.perf_counter()
                evaluate(dataset,manifest,cfg,Baseline(family,params,316))
                timings[family].append(time.perf_counter()-start)
            print(family,timings[family],flush=True)
    return timings


if __name__=="__main__":
    values=measure()
    print(json.dumps({"candidate_seconds":values,
                      "primary_minutes_proxy":21*sum(sum(ts)+max(ts) for ts in values.values())/60}))

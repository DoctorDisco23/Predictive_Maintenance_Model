"""Frozen CPU-only reference estimators. Grid order defines simplicity tie breaks."""
from itertools import product
import numpy as np
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import HistGradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.multioutput import MultiOutputRegressor
from sklearn.neighbors import KNeighborsRegressor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures, StandardScaler

from .engine import digest


def grid(**fields):
    return [dict(zip(fields, values)) for values in product(*fields.values())]


GRIDS = {
    "B0":[{}], "B1":[{}], "B2":grid(alpha=[10.,1.,.1,.001]),
    "B3":grid(degree=[2],alpha=[10.,1.,.1,.001]),
    "B4":grid(n_neighbors=[21,9,3],weights=["uniform","distance"]),
    "B5":grid(n_estimators=[100],max_depth=[12,None],min_samples_leaf=[4,1]),
    "B6":grid(max_iter=[100,200],max_leaf_nodes=[15,31],learning_rate=[.05,.1]),
}
PREPROCESS = {name: "standardise" if name in ("B2","B3","B4") else "identity" for name in GRIDS}


def select_candidate(identifier, scores):
    """Return the first frozen-grid candidate within 1e-12 of the minimum."""
    if identifier not in GRIDS or len(scores) != len(GRIDS[identifier]):
        raise ValueError("Scores must cover the complete frozen candidate grid")
    if not all(np.isfinite(score) for score in scores):
        raise ValueError("Selection scores must be finite")
    minimum = min(scores)
    return next(candidate for candidate, score in zip(GRIDS[identifier], scores)
                if score <= minimum + 1e-12)


def selection_score(compressor_mae, turbine_mae):
    if not all(np.isfinite(value) and value >= 0 for value in (compressor_mae, turbine_mae)):
        raise ValueError("MAEs must be finite and nonnegative")
    return 0.5 * (compressor_mae / 0.050 + turbine_mae / 0.025)


def check_parameters(identifier, parameters, seed):
    if identifier not in GRIDS or digest(parameters) not in {digest(p) for p in GRIDS[identifier]}:
        raise ValueError("Unknown family or hyperparameters outside the frozen grid")
    if type(seed) is not int or not 0 <= seed < 2**32:
        raise ValueError("Invalid estimator seed")


class Baseline:
    def __init__(self,identifier,parameters,seed):
        check_parameters(identifier, parameters, seed)
        self.identifier=identifier
        self.parameters=dict(parameters)
        p=self.parameters
        if identifier=="B0":
            self.model=DummyRegressor(strategy="mean")
        elif identifier=="B1":
            self.model=LinearRegression()
        elif identifier=="B2":
            self.model=Ridge(alpha=p["alpha"],solver="svd")
        elif identifier=="B3":
            self.model=make_pipeline(PolynomialFeatures(degree=2,include_bias=False),
                                     StandardScaler(), Ridge(alpha=p["alpha"],solver="cholesky"))
        elif identifier=="B4":
            self.model=KNeighborsRegressor(**p,metric="euclidean",n_jobs=1)
        elif identifier=="B5":
            self.model=RandomForestRegressor(**p,random_state=seed,n_jobs=1)
        else:
            self.model=MultiOutputRegressor(HistGradientBoostingRegressor(
                **p,early_stopping=False,random_state=seed),n_jobs=1)

    def fit(self,x,y):
        self.model.fit(np.asarray(x,dtype=float),np.asarray(y,dtype=float))

    def predict(self,x):
        return self.model.predict(np.asarray(x,dtype=float))

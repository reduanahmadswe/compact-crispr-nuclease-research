"""Frozen-representation probes: logistic regression and kNN.

A probe is deliberately weak. The question is how much class information a
frozen representation already carries, so anything with the capacity to learn
the task itself would confound the measurement. No fine-tuning, no deep heads.
"""
from __future__ import annotations

from typing import Any, Dict, Sequence

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GroupKFold, GridSearchCV
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

PROBES: Dict[str, Dict[str, Any]] = {
    "logreg": {"estimator": LogisticRegression(max_iter=5000, class_weight="balanced"),
               "grid": {"clf__C": [0.01, 0.1, 1.0, 10.0]}},
    "knn": {"estimator": KNeighborsClassifier(metric="cosine", weights="distance"),
            "grid": {"clf__n_neighbors": [1, 3, 5, 11]}},
}


def build_probe(kind: str = "logreg", scale: bool = True) -> Pipeline:
    if kind not in PROBES:
        raise ValueError(f"unknown probe {kind!r}; choose from {sorted(PROBES)}")
    steps = ([("scaler", StandardScaler())] if scale else []) + [("clf", PROBES[kind]["estimator"])]
    return Pipeline(steps)


def fit_probe_nested(features: np.ndarray, labels: Sequence[str], groups: Sequence[Any],
                     kind: str = "logreg", inner_splits: int = 3,
                     seed: int = 0, n_jobs: int = 1) -> GridSearchCV:
    """Tune hyper-parameters inside the training folds only, grouping by cluster.

    `groups` must be the cluster ids. Using GroupKFold for the inner loop stops
    the hyper-parameter choice from itself leaking homologous sequences.
    """
    features = np.asarray(features)
    if features.ndim != 2:
        raise ValueError(f"features must be 2-D, got shape {features.shape}")
    if not (len(features) == len(labels) == len(groups)):
        raise ValueError("features, labels and groups must have equal length")
    n_groups = len(set(groups))
    if n_groups < 2:
        raise ValueError(f"need >=2 distinct clusters for grouped CV, got {n_groups}")
    search = GridSearchCV(
        build_probe(kind), PROBES[kind]["grid"],
        cv=GroupKFold(n_splits=min(inner_splits, n_groups)),
        scoring="matthews_corrcoef", n_jobs=n_jobs, refit=True)
    search.fit(features, list(labels), groups=list(groups))
    return search

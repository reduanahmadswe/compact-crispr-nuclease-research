"""Identity-stratified evaluation: the core reporting unit of this study.

A single aggregate score hides the effect being measured. Every metric is
reported within strata defined by each test sequence's maximum identity to the
training set, because that is where leakage-driven inflation lives.
"""
from __future__ import annotations

from typing import Any, Dict, List, Sequence

import numpy as np
import pandas as pd

from src.evaluation.metrics import classification_metrics, cluster_bootstrap_ci


def assign_strata(max_identity: Sequence[float],
                  strata: Sequence[Sequence[float]]) -> List[str]:
    """Map each max-identity value to a '[lo,hi)%' stratum label."""
    labels = []
    for value in max_identity:
        placed = None
        for lo, hi in strata:
            if value is not None and not (isinstance(value, float) and np.isnan(value)) \
               and lo <= value < hi:
                placed = f"{int(lo)}-{int(hi)}%"
                break
        labels.append(placed if placed else "unassigned")
    return labels


def evaluate_by_stratum(frame: pd.DataFrame, strata: Sequence[Sequence[float]],
                        n_boot: int = 1000, seed: int = 0) -> pd.DataFrame:
    """Per-stratum metrics with cluster-level CIs.

    `frame` needs columns: y_true, y_pred, cluster, max_identity, and optionally
    `model` and `split` which are carried through as grouping keys.
    """
    required = {"y_true", "y_pred", "cluster", "max_identity"}
    missing = required - set(frame.columns)
    if missing:
        raise KeyError(f"frame is missing columns: {sorted(missing)}")
    work = frame.copy()
    work["stratum"] = assign_strata(work.max_identity.tolist(), strata)

    keys = [c for c in ("model", "split") if c in work.columns]
    rows: List[Dict[str, Any]] = []
    for group_values, sub in work.groupby(keys + ["stratum"], dropna=False):
        values = group_values if isinstance(group_values, tuple) else (group_values,)
        record = dict(zip(keys + ["stratum"], values))
        record.update(classification_metrics(sub.y_true, sub.y_pred))
        record.update({f"mcc_{k}": v for k, v in
                       cluster_bootstrap_ci(sub.y_true, sub.y_pred, sub.cluster,
                                            n_boot=n_boot, seed=seed).items()})
        rows.append(record)
    return pd.DataFrame(rows)


def leakage_delta(stratified: pd.DataFrame, metric: str = "mcc") -> pd.DataFrame:
    """Difference in a metric between the leaky random split and the cluster split.

    This is the quantity RQ1 asks for. A large positive delta means the random
    split was flattering the model.
    """
    if "split" not in stratified.columns:
        raise KeyError("stratified results must carry a 'split' column to compute a delta")
    keys = [c for c in ("model", "stratum") if c in stratified.columns]
    wide = stratified.pivot_table(index=keys, columns="split", values=metric).reset_index()
    if not {"fold_random", "fold_cluster"}.issubset(wide.columns):
        raise KeyError("expected both 'fold_random' and 'fold_cluster' split labels")
    wide[f"{metric}_leakage_delta"] = wide["fold_random"] - wide["fold_cluster"]
    return wide

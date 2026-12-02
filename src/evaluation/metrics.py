"""Metrics, calibration and cluster-level bootstrap confidence intervals."""
from __future__ import annotations

from typing import Any, Dict, Sequence, Tuple

import numpy as np
from sklearn.metrics import (balanced_accuracy_score, f1_score,
                             matthews_corrcoef, precision_recall_curve, auc)


def classification_metrics(y_true: Sequence[str], y_pred: Sequence[str]) -> Dict[str, float]:
    """MCC, macro-F1 and balanced accuracy. Null predictions count as wrong."""
    y_true = list(y_true)
    y_pred = ["__none__" if p is None or (isinstance(p, float) and np.isnan(p)) else p
              for p in y_pred]
    if not y_true:
        raise ValueError("empty evaluation set")
    return {"mcc": float(matthews_corrcoef(y_true, y_pred)),
            "macro_f1": float(f1_score(y_true, y_pred, average="macro", zero_division=0)),
            "balanced_accuracy": float(balanced_accuracy_score(y_true, y_pred)),
            "n": len(y_true)}


def macro_auprc(y_true: Sequence[str], proba: np.ndarray, classes: Sequence[str]) -> float:
    """Macro-averaged area under the precision-recall curve (one-vs-rest)."""
    proba = np.asarray(proba)
    if proba.shape[1] != len(classes):
        raise ValueError("proba columns must match len(classes)")
    scores = []
    for index, cls in enumerate(classes):
        binary = np.array([1 if t == cls else 0 for t in y_true])
        if binary.sum() == 0:
            continue
        precision, recall, _ = precision_recall_curve(binary, proba[:, index])
        scores.append(auc(recall, precision))
    return float(np.mean(scores)) if scores else float("nan")


def expected_calibration_error(confidences: Sequence[float], correct: Sequence[bool],
                               n_bins: int = 10) -> Tuple[float, Dict[str, list]]:
    """ECE plus the reliability-diagram data.

    Confidence is the predicted probability of the predicted class.
    """
    confidences = np.asarray(confidences, dtype=float)
    correct = np.asarray(correct, dtype=bool)
    if len(confidences) != len(correct):
        raise ValueError("confidences and correct must have equal length")
    edges = np.linspace(0.0, 1.0, n_bins + 1)
    ece, curve = 0.0, {"bin_center": [], "accuracy": [], "confidence": [], "count": []}
    for low, high in zip(edges[:-1], edges[1:]):
        mask = (confidences > low) & (confidences <= high)
        if not mask.any():
            continue
        acc, conf = correct[mask].mean(), confidences[mask].mean()
        ece += (mask.sum() / len(confidences)) * abs(acc - conf)
        curve["bin_center"].append(float((low + high) / 2))
        curve["accuracy"].append(float(acc))
        curve["confidence"].append(float(conf))
        curve["count"].append(int(mask.sum()))
    return float(ece), curve


def cluster_bootstrap_ci(y_true: Sequence[str], y_pred: Sequence[str], clusters: Sequence[Any],
                         metric: str = "mcc", n_boot: int = 1000, seed: int = 0,
                         alpha: float = 0.05) -> Dict[str, float]:
    """Percentile CI obtained by resampling CLUSTERS with replacement.

    Resampling sequences instead of clusters treats homologues as independent
    observations and produces intervals that are too narrow.
    """
    y_true, y_pred, clusters = list(y_true), list(y_pred), list(clusters)
    by_cluster: Dict[Any, list] = {}
    for t, p, c in zip(y_true, y_pred, clusters):
        by_cluster.setdefault(c, []).append((t, p))
    keys = list(by_cluster)
    if len(keys) < 2:
        return {"point": float("nan"), "lo": float("nan"), "hi": float("nan"),
                "n_clusters": len(keys), "note": "too few clusters for a bootstrap CI"}
    rng = np.random.default_rng(seed)
    point = classification_metrics(y_true, y_pred)[metric]
    draws = []
    for _ in range(n_boot):
        picked = rng.choice(len(keys), size=len(keys), replace=True)
        pairs = [pair for i in picked for pair in by_cluster[keys[i]]]
        tt = [p[0] for p in pairs]
        pp = [p[1] for p in pairs]
        if len(set(tt)) < 2:
            continue
        draws.append(classification_metrics(tt, pp)[metric])
    if not draws:
        return {"point": point, "lo": float("nan"), "hi": float("nan"),
                "n_clusters": len(keys), "note": "bootstrap resamples were degenerate"}
    return {"point": float(point),
            "lo": float(np.percentile(draws, 100 * alpha / 2)),
            "hi": float(np.percentile(draws, 100 * (1 - alpha / 2))),
            "n_clusters": len(keys), "n_boot_effective": len(draws)}

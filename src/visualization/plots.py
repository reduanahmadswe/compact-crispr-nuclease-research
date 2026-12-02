"""Figure helpers used by the notebooks and by scripts/run_pipeline.py."""
from __future__ import annotations

from typing import Dict, Sequence

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


def _save(fig, path: str, dpi: int = 300):
    fig.savefig(path, dpi=dpi, bbox_inches="tight")
    plt.close(fig)
    return path


def plot_cluster_curve(redundancy: pd.DataFrame, path: str,
                       family_columns: Sequence[str] | None = None) -> str:
    """Cluster count against clustering identity threshold, one line per family."""
    family_columns = family_columns or [c for c in redundancy.columns if c.startswith("clusters_")]
    fig, ax = plt.subplots(figsize=(4.2, 3.4))
    x = redundancy["identity_threshold_pct"].values
    for column in family_columns:
        ax.plot(x, redundancy[column].values, "-o", ms=3, lw=1.3,
                label=column.replace("clusters_", ""))
    ax.set_xlim(max(x) + 4, min(x) - 4)
    ax.set_yscale("log")
    ax.set_xlabel("clustering identity threshold (%)")
    ax.set_ylabel("independent clusters")
    ax.legend(frameon=False, fontsize=6, ncol=2)
    return _save(fig, path)


def plot_identity_heatmap(matrix: pd.DataFrame, path: str,
                          label: str = "median best-hit identity (%)") -> str:
    """Annotated cross-family identity heatmap."""
    fig, ax = plt.subplots(figsize=(4.6, 3.8))
    values = matrix.values.astype(float)
    image = ax.imshow(values, cmap="YlOrRd", vmin=0, vmax=100)
    ax.set_xticks(range(len(matrix.columns)))
    ax.set_xticklabels(matrix.columns, rotation=42, ha="right", fontsize=6)
    ax.set_yticks(range(len(matrix.index)))
    ax.set_yticklabels(matrix.index, fontsize=6)
    for i in range(values.shape[0]):
        for j in range(values.shape[1]):
            ax.text(j, i, f"{values[i, j]:.0f}", ha="center", va="center", fontsize=5.5,
                    color="white" if values[i, j] > 55 else "black")
    fig.colorbar(image, ax=ax, fraction=0.045).set_label(label, fontsize=6)
    return _save(fig, path)


def plot_stratified_metric(stratified: pd.DataFrame, path: str, metric: str = "mcc") -> str:
    """Grouped bars of a metric by identity stratum, split type and model.

    Intended for the main result figure once the pipeline has produced real
    predictions; it draws whatever rows it is given and invents nothing.
    """
    if metric not in stratified.columns:
        raise KeyError(f"{metric!r} not in results columns {list(stratified.columns)}")
    order = sorted(stratified["stratum"].unique())
    models = sorted(stratified.get("model", pd.Series(["model"] * len(stratified))).unique())
    fig, ax = plt.subplots(figsize=(5.4, 3.4))
    width = 0.8 / max(len(models), 1)
    for index, model in enumerate(models):
        sub = stratified[stratified.get("model", model) == model].set_index("stratum")
        heights = [sub[metric].get(s, np.nan) for s in order]
        ax.bar(np.arange(len(order)) + index * width, heights, width=width, label=str(model))
    ax.set_xticks(np.arange(len(order)) + 0.4 - width / 2)
    ax.set_xticklabels(order)
    ax.set_xlabel("maximum identity to training set")
    ax.set_ylabel(metric.upper())
    ax.legend(frameon=False, fontsize=6)
    return _save(fig, path)


def plot_reliability(curve: Dict[str, list], path: str, ece: float | None = None) -> str:
    """Reliability diagram from metrics.expected_calibration_error output."""
    fig, ax = plt.subplots(figsize=(3.6, 3.4))
    ax.plot([0, 1], [0, 1], ls="--", lw=0.9, color="#888888")
    ax.plot(curve["confidence"], curve["accuracy"], "-o", ms=4, lw=1.4, color="#c1452b")
    ax.set_xlabel("mean predicted confidence")
    ax.set_ylabel("observed accuracy")
    if ece is not None:
        ax.set_title(f"ECE = {ece:.3f}", loc="left", fontsize=8)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    return _save(fig, path)

"""Build cluster-level (leakage-controlled) and random (leaky) cross-validation splits.

The contrast between the two is the primary experimental manipulation of this
study: the difference in a metric between them estimates how much of a reported
score is attributable to homology leakage.
"""
from __future__ import annotations

import os as _os, sys as _sys
_ROOT = _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
if _ROOT not in _sys.path:
    _sys.path.insert(0, _ROOT)   # allow `python src/<pkg>/<module>.py` from the repo root

import argparse
from typing import Dict, List

import numpy as np
import pandas as pd


def cluster_level_folds(accessions: List[str], cluster_of: Dict[str, str],
                        labels: List[str], n_folds: int = 5, seed: int = 0) -> pd.DataFrame:
    """Assign whole clusters to folds, balancing label composition greedily.

    Clusters are shuffled, then placed into the fold that currently holds the
    fewest sequences of that cluster's majority label. This keeps rare classes
    present in every fold without ever splitting a cluster.
    """
    if len(accessions) != len(labels):
        raise ValueError("accessions and labels must have the same length")
    frame = pd.DataFrame({"accession": accessions, "label": labels})
    missing = [a for a in accessions if a not in cluster_of]
    if missing:
        raise KeyError(f"{len(missing)} accessions have no cluster assignment "
                       f"(first: {missing[:3]}). Did clustering run on this exact FASTA?")
    frame["cluster"] = frame.accession.map(cluster_of)

    rng = np.random.default_rng(seed)
    clusters = frame.groupby("cluster").agg(
        size=("accession", "size"),
        majority=("label", lambda s: s.value_counts().idxmax())).reset_index()
    clusters = clusters.iloc[rng.permutation(len(clusters))]

    load: Dict[int, Dict[str, int]] = {f: {} for f in range(n_folds)}
    assignment: Dict[str, int] = {}
    for _, row in clusters.iterrows():
        target = min(range(n_folds), key=lambda f: (load[f].get(row.majority, 0),
                                                    sum(load[f].values())))
        assignment[row.cluster] = target
        load[target][row.majority] = load[target].get(row.majority, 0) + int(row["size"])
    frame["fold_cluster"] = frame.cluster.map(assignment)
    return frame


def random_folds(frame: pd.DataFrame, n_folds: int = 5, seed: int = 0) -> pd.DataFrame:
    """Add a deliberately leaky random fold assignment as the contrast condition."""
    rng = np.random.default_rng(seed)
    frame = frame.copy()
    frame["fold_random"] = rng.integers(0, n_folds, size=len(frame))
    return frame


def split_summary(frame: pd.DataFrame) -> pd.DataFrame:
    """Per-fold counts of sequences, clusters and labels, for both split types."""
    rows = []
    for kind in ("fold_cluster", "fold_random"):
        if kind not in frame:
            continue
        for fold, sub in frame.groupby(kind):
            rows.append({"split": kind, "fold": int(fold), "n_sequences": len(sub),
                         "n_clusters": sub.cluster.nunique(), "n_labels": sub.label.nunique()})
    return pd.DataFrame(rows)


def main() -> None:
    from src.config import add_common_args, load_config
    from src.clustering.run_mmseqs import load_clusters
    parser = add_common_args(argparse.ArgumentParser(description=__doc__))
    parser.add_argument("--sequences", required=True, help="CSV with accession,family columns")
    parser.add_argument("--clusters", required=True, help="mmseqs *_cluster.tsv")
    args = parser.parse_args()
    cfg = load_config(args.config)
    seed = args.seed if args.seed is not None else cfg["seed"]
    data = pd.read_csv(args.sequences)
    frame = cluster_level_folds(data.accession.tolist(), load_clusters(args.clusters),
                                data.family.tolist(), cfg["splits"]["n_folds"], seed)
    if cfg["splits"]["build_leaky_contrast"]:
        frame = random_folds(frame, cfg["splits"]["n_folds"], seed)
    out = args.out or "data/processed/splits.csv"
    frame.to_csv(out, index=False)
    print(split_summary(frame).to_string(index=False))
    print(f"[splits] written to {out}")


if __name__ == "__main__":
    main()

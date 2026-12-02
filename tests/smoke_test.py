"""Smoke tests for the stages that can run without external binaries or a GPU.

These are the only parts of the codebase that have actually been executed.
Everything else is marked `not executed` in PROJECT_STATUS.md. Run with:

    python tests/smoke_test.py
"""
from __future__ import annotations

import os
import sys
import tempfile

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.baselines.kmer_baseline import kmer_features, kmer_vocabulary
from src.clustering.make_splits import cluster_level_folds, random_folds, split_summary
from src.classification.probe import build_probe, fit_probe_nested
from src.evaluation.metrics import (classification_metrics, cluster_bootstrap_ci,
                                    expected_calibration_error, macro_auprc)
from src.evaluation.stratified_eval import assign_strata, evaluate_by_stratum, leakage_delta
from src.preprocessing.filter_sequences import filter_family, read_fasta
from src.visualization.plots import plot_cluster_curve, plot_identity_heatmap, plot_reliability

RESULTS = []


def check(name, condition, detail=""):
    RESULTS.append((name, bool(condition), detail))
    print(f"  [{'PASS' if condition else 'FAIL'}] {name} {detail}")


def test_kmer():
    seqs = ["ACDEFGHIKLMNPQRSTVWY" * 3, "AAAACCCCDDDD"]
    vocab = kmer_vocabulary(3)
    feats = kmer_features(seqs, 3, vocab)
    check("kmer vocabulary size == 8000", len(vocab) == 8000)
    check("kmer matrix shape", feats.shape == (2, 8000), str(feats.shape))
    check("kmer rows sum to 1", np.allclose(feats.sum(1), 1.0))


def test_filter():
    with tempfile.TemporaryDirectory() as tmp:
        fasta = os.path.join(tmp, "f.fasta")
        with open(fasta, "w", encoding="utf-8") as handle:
            handle.write(">sp|P1|A\n" + "A" * 400 + "\n")
            handle.write(">sp|P2|B\n" + "A" * 399 + "X\n")   # non-standard residue
            handle.write(">sp|P3|C\n" + "A" * 10 + "\n")      # too short
        tsv = os.path.join(tmp, "f.tsv")
        pd.DataFrame({"Entry": ["P1", "P2", "P3"], "Length": [400, 400, 10],
                      "Fragment": [None, None, None], "Organism": ["x"] * 3,
                      "Protein existence": ["Predicted"] * 3,
                      "Reviewed": ["unreviewed"] * 3}).to_csv(tsv, sep="\t", index=False)
        cfg = {"drop_fragments": True, "allowed_residues": "ACDEFGHIKLMNPQRSTVWY",
               "length_percentile_low": 0, "length_percentile_high": 100,
               "absolute_min_length": 100, "absolute_max_length": 2500}
        kept, dropped = filter_family(tsv, fasta, "demo", cfg)
        check("filter keeps the clean sequence", list(kept.accession) == ["P1"], str(list(kept.accession)))
        check("filter flags non-standard residue",
              "non_standard_residue" in set(dropped.reason), str(sorted(set(dropped.reason))))
        check("read_fasta parses accessions", [a for a, _ in read_fasta(fasta)] == ["P1", "P2", "P3"])


def test_splits():
    accs = [f"A{i}" for i in range(60)]
    clusters = {a: f"C{i // 3}" for i, a in enumerate(accs)}       # 20 clusters of 3
    labels = ["x" if i % 2 else "y" for i in range(60)]
    frame = cluster_level_folds(accs, clusters, labels, n_folds=5, seed=0)
    frame = random_folds(frame, n_folds=5, seed=0)
    intact = frame.groupby("cluster").fold_cluster.nunique().max()
    check("no cluster is split across folds", intact == 1, f"max folds per cluster = {intact}")
    check("all folds populated", frame.fold_cluster.nunique() == 5)
    check("split summary builds", len(split_summary(frame)) == 10)
    try:
        cluster_level_folds(accs, {}, labels)
        check("missing cluster raises", False)
    except KeyError:
        check("missing cluster raises KeyError", True)


def test_metrics():
    y_true = ["a", "a", "b", "b", "c", "c"] * 4
    y_pred = ["a", "b", "b", "b", "c", "a"] * 4
    m = classification_metrics(y_true, y_pred)
    check("metrics keys", set(m) >= {"mcc", "macro_f1", "balanced_accuracy", "n"})
    check("mcc in range", -1 <= m["mcc"] <= 1, f"mcc={m['mcc']:.3f}")
    none_handled = classification_metrics(["a", "b"], ["a", None])
    check("None prediction counted as wrong", none_handled["n"] == 2)
    ece, curve = expected_calibration_error([0.9, 0.8, 0.6, 0.55], [True, True, False, True])
    check("ece in [0,1]", 0 <= ece <= 1, f"ece={ece:.3f}")
    check("reliability curve populated", len(curve["accuracy"]) >= 1)
    proba = np.tile(np.array([[0.7, 0.2, 0.1]]), (len(y_true), 1))
    check("macro auprc finite", np.isfinite(macro_auprc(y_true, proba, ["a", "b", "c"])))
    ci = cluster_bootstrap_ci(y_true, y_pred, [f"c{i//2}" for i in range(len(y_true))], n_boot=200)
    check("bootstrap CI ordered", ci["lo"] <= ci["point"] <= ci["hi"],
          f"{ci['lo']:.3f} <= {ci['point']:.3f} <= {ci['hi']:.3f}")
    degenerate = cluster_bootstrap_ci(["a", "b"], ["a", "b"], ["c0", "c0"], n_boot=10)
    check("single-cluster CI degrades gracefully", "note" in degenerate)


def test_stratified():
    n = 60
    rng = np.random.default_rng(0)
    frame = pd.DataFrame({
        "y_true": rng.choice(["a", "b"], n),
        "cluster": [f"c{i//3}" for i in range(n)],
        "max_identity": rng.uniform(5, 95, n),
        "model": "demo",
        "split": np.where(np.arange(n) % 2 == 0, "fold_random", "fold_cluster")})
    frame["y_pred"] = np.where(rng.uniform(size=n) < 0.75, frame.y_true,
                               np.where(frame.y_true == "a", "b", "a"))
    strata = [[0, 30], [30, 50], [50, 101]]
    check("assign_strata labels all rows",
          "unassigned" not in set(assign_strata(frame.max_identity.tolist(), strata)))
    res = evaluate_by_stratum(frame, strata, n_boot=100)
    check("stratified results produced", len(res) > 0, f"{len(res)} rows")
    delta = leakage_delta(res)
    check("leakage delta computed", "mcc_leakage_delta" in delta.columns)
    try:
        evaluate_by_stratum(frame.drop(columns=["cluster"]), strata)
        check("missing column raises", False)
    except KeyError:
        check("missing column raises KeyError", True)


def test_probe_and_plots(repo_root):
    sample = os.path.join(repo_root, "data", "processed", "identity_sample_1300.csv")
    clusters = os.path.join(repo_root, "data", "processed", "identity_sample_1300_clusters.csv")
    data = pd.read_csv(sample).rename(columns={"acc": "accession"})
    data = data.merge(pd.read_csv(clusters)[["accession", "cluster_id_30pct"]], on="accession")
    # stratified subsample so every family and several clusters are represented
    data = (data.groupby("family", group_keys=False)
                .apply(lambda g: g.sample(min(len(g), 40), random_state=0))
                .reset_index(drop=True))
    feats = kmer_features(data.seq.tolist(), 2)
    search = fit_probe_nested(feats, data.family.tolist(), data.cluster_id_30pct.tolist(),
                              kind="logreg", inner_splits=2)
    check("probe fits on real sequences", hasattr(search, "best_score_"),
          f"best inner MCC = {search.best_score_:.3f}")
    check("probe pipeline builds for knn", build_probe("knn") is not None)
    try:
        build_probe("nope")
        check("unknown probe raises", False)
    except ValueError:
        check("unknown probe raises ValueError", True)

    with tempfile.TemporaryDirectory() as tmp:
        red = pd.read_csv(os.path.join(repo_root, "analysis", "redundancy_report.csv"))
        p1 = plot_cluster_curve(red, os.path.join(tmp, "a.png"))
        cm = pd.read_csv(os.path.join(repo_root, "analysis", "cross_family_identity.csv"), index_col=0)
        p2 = plot_identity_heatmap(cm, os.path.join(tmp, "b.png"))
        _, curve = expected_calibration_error([0.9, 0.7, 0.5], [True, False, True])
        p3 = plot_reliability(curve, os.path.join(tmp, "c.png"), ece=0.1)
        check("three figures render", all(os.path.getsize(p) > 1000 for p in (p1, p2, p3)))


def main() -> int:
    repo_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    print("k-mer baseline");      test_kmer()
    print("preprocessing");       test_filter()
    print("splits");              test_splits()
    print("metrics");             test_metrics()
    print("stratified eval");     test_stratified()
    print("probe and plots");     test_probe_and_plots(repo_root)
    failed = [r for r in RESULTS if not r[1]]
    print(f"\n{len(RESULTS) - len(failed)}/{len(RESULTS)} checks passed")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())

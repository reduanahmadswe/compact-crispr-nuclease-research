# Methodology


> **Evidence tiers used throughout this repository**
> **[E]** published finding, DOI given · **[M]** measurement made in this project, code and data included · **[H]** hypothesis or interpretation of the authors, not yet demonstrated


![Pipeline](../figures/fig_pipeline.png)

## 1. Dataset acquisition
Full family sets are pulled from the UniProtKB REST `stream` endpoint by
InterPro signature (`src/data_collection/fetch_uniprot.py`). Every download
records the resolved URL, the `X-UniProt-Release` header, the retrieval
timestamp and a sha256 of the payload into
`data/metadata/download_manifest.json`. Without that record the counts cannot
be audited later.

## 2. Filtering
`src/preprocessing/filter_sequences.py` drops fragments, sequences containing
non-standard residues (X, B, Z, J, U, O) and length outliers, using per-family
5th-95th percentiles bounded by absolute limits rather than hard-coded cutoffs.
Every exclusion is written to `exclusion_log.csv` with its reason; the log is a
deliverable, not a side effect.

## 3. Labelling policy
Silver labels are InterPro signature memberships and are **never** described as
functional labels. The gold panel is literature-curated and used only as an
external test set. Hard negatives are nuclease-dead exapted TnpB homologues.
See [dataset_feasibility.md](dataset_feasibility.md).

## 4. Homology-aware splitting
`mmseqs easy-cluster --min-seq-id 0.3 -c 0.8 --cov-mode 0`
(`src/clustering/run_mmseqs.py`), then whole clusters - never individual
sequences - are assigned to folds (`src/clustering/make_splits.py`). Cluster
assignment is greedy and label-balanced so rare classes appear in every fold.
A deliberately leaky random split is built over the same data; **the contrast
between the two splits is the primary experimental manipulation**, not a
robustness check.

## 5. Breaking label circularity
InterPro and Pfam signatures *are* profile HMMs. Scoring test sequences with
the Pfam HMMs would evaluate a model against the labels it produced. Instead,
`src/baselines/alignment_baselines.py` aligns the training-fold sequences of
each class with MAFFT and builds a fresh HMM with `hmmbuild`, then scores the
test fold with `hmmsearch`. **[H]** We have not found this control in the Cas
classification literature; it should be presented as a contribution.

## 6. Representations
Frozen, mean-pooled, per-sequence embeddings; no fine-tuning
(`src/embedding_extraction/extract_embeddings.py`). ESM-2 at 35M, 150M and
650M; ESM-C; ProtT5-XL-UniRef50.

**Long-sequence policy.** ESM-2 reports `max_position_embeddings = 1026`
(verified from the HuggingFace config on 2026-12-02), i.e. about 1,022 usable
residues. Cas9 (median 1,203 aa) and Cas12a (median 1,268 aa) exceed this;
the compact families do not. Silent truncation would therefore bias the
comparison by class. The configured default is `chunk_mean` - split into
<=1,022-residue pieces and average the pooled vectors weighted by piece length -
and the same policy is applied to every model. `truncate` is available as a
sensitivity analysis.

## 7. Baselines
- **BLASTp top-hit** label transfer, with unmatched queries recorded as null
  predictions rather than dropped, so recall is not inflated.
- **De-novo profile HMM** per class, rebuilt per fold (Section 5).
- **k-mer composition + logistic regression** (`src/baselines/kmer_baseline.py`)
  as a transparent floor. If a PLM does not beat a count vector under the same
  split, the representation is not contributing.

## 8. Probes
Logistic regression (L2, balanced class weights) and cosine kNN only
(`src/classification/probe.py`). Hyper-parameters are tuned by `GridSearchCV`
with `GroupKFold` **inside** the training folds, grouped by cluster, so the
hyper-parameter choice cannot itself leak homologues.

## 9. Confounder control
A taxonomy-held-out split (test genera absent from training) addresses RQ5;
length-matched controls test whether classes are separable by length alone.

## 10. Evaluation
Each test sequence is assigned to a stratum by its **maximum identity to the
training set**: 0-30%, 30-50%, 50-100%. Metrics: MCC (primary; robust to class
imbalance), macro-F1, macro-AUPRC, balanced accuracy
(`src/evaluation/metrics.py`, `src/evaluation/stratified_eval.py`).

**Confidence intervals are bootstrapped over clusters, not sequences.**
Resampling sequences treats homologues as independent observations and yields
intervals that are too narrow. `cluster_bootstrap_ci` refuses to produce an
interval when fewer than two clusters are available and returns an explanatory
note instead.

## 11. Reliability layer
Reliability diagram and expected calibration error; abstention at a calibrated
confidence threshold with coverage reported alongside precision; paired model
comparisons by McNemar or permutation test with Benjamini-Hochberg correction.

## 12. Pitfalls and the specific control for each

| Pitfall | Control |
|---|---|
| Data leakage | cluster-level split; the leaky split reported as a contrast, not hidden |
| Sequence redundancy | 30% identity / 80% coverage clustering; cluster-level bootstrap |
| Label imbalance | MCC and AUPRC as primary; label-balanced cluster assignment; accuracy never the headline |
| Overfitting | frozen features, probe only, nested CV, test folds touched once |
| Unfair comparison | identical splits, identical long-sequence policy and identical probe across models |
| Label circularity | HMMs rebuilt per fold rather than taken from Pfam |
| Taxonomic confounding | taxonomy-held-out split |
| Unsupported biological claims | reporting rule: conclusions are about signature assignment and representation geometry only |

## Statistical reporting checklist

- n reported as both sequences and clusters, per stratum.
- Point estimate plus 95% cluster-bootstrap CI for every headline metric.
- Paired tests between models on identical folds, BH-corrected.
- Any stratum with fewer than two clusters reported as "not estimable", never
  as a point value without an interval.

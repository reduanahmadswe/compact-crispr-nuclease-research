# Project Status

Generated 2 December 2026. This file records what has actually been executed.
Nothing elsewhere in the repository describes code as tested unless it appears
as **executed** below.

## 1. Research phase

| Phase | Status |
|---|---|
| Literature review (74 verified references) | **complete** |
| Research gap verification | **complete** - primary gap narrowed to the domain after prior art was found |
| Dataset feasibility audit | **complete** - UniProt release 2026_04 |
| Redundancy / cross-family identity measurement | **complete on a 1,300-sequence subsample**; must be repeated at full scale |
| Model and baseline comparison | **complete** except ESM-C dimensions |
| Methodology design | **complete** |
| Benchmark execution | **not started** |
| Manuscript | **not started** |

## 2. Code execution status

`python tests/smoke_test.py` → **26/26 checks pass, exit code 0**.

| File | Status | Evidence |
|---|---|---|
| `src/config.py` | **executed** | loaded by every tested script |
| `src/data_collection/fetch_uniprot.py` | **executed** | real download of Cas12b_IPR053603 (21 entries); manifest captured UniProt release `2026_04`, 7,137 B TSV, sha256 recorded |
| `src/preprocessing/filter_sequences.py` | **executed** | CLI run on the downloaded family: 19 kept, 2 dropped with reason `length_outside_542_1472`; FASTA and exclusion log written |
| `src/sequence_analysis/pairwise_identity.py` | **functions executed, CLI not** | the 1,300 x 1,300 matrix was produced by importing `build_sample()` and `_row()` into a 16-process pool; the `__main__` block itself was never run as a standalone command |
| `src/clustering/make_splits.py` | **executed** | smoke test: no cluster split across folds, all 5 folds populated, KeyError raised on unmapped accessions |
| `src/clustering/run_mmseqs.py` | **not executed** | MMseqs2 has no win-64 build; `check_binary()` was executed and raises the intended `EnvironmentError` |
| `src/embedding_extraction/extract_embeddings.py` | **not executed** | no GPU and no torch in the study environment; shard/checkpoint logic is untested |
| `src/baselines/kmer_baseline.py` | **executed** | smoke test: 8,000-dim vocabulary, row sums 1.0; also fitted on 1,300 real sequences |
| `src/baselines/alignment_baselines.py` | **not executed** | BLAST+/HMMER/MAFFT absent; `_require()` was executed and raises the intended `EnvironmentError` |
| `src/classification/probe.py` | **executed** | nested `GroupKFold` grid search fitted on real k-mer features, best inner MCC 0.543 |
| `src/evaluation/metrics.py` | **executed** | MCC, macro-F1, balanced accuracy, macro-AUPRC, ECE and cluster bootstrap all exercised, including the degenerate single-cluster path |
| `src/evaluation/stratified_eval.py` | **executed** | stratum assignment, per-stratum evaluation and `leakage_delta` exercised on synthetic predictions |
| `src/visualization/plots.py` | **executed** | `plot_cluster_curve`, `plot_identity_heatmap`, `plot_reliability` rendered from the real analysis CSVs |
| `scripts/setup_environment.py` | **executed** | exit 0; correctly reported absent torch/transformers and absent external binaries |
| `scripts/download_data.py` | **executed** | end-to-end against UniProt |
| `scripts/run_pipeline.py` | **executed with `--dry-run` only** | stage orchestration beyond the dry run is **not implemented**; the script says so when invoked without `--dry-run` |
| `notebooks/*.ipynb` (7) | **not executed** | written against the `src/` API; no stored outputs |

### Known limitation discovered during testing

`python -m src.<package>.<module>` fails with
`ModuleNotFoundError: No module named 'src'` in environments that set
`PYTHONSAFEPATH`. Each runnable module now inserts the repository root into
`sys.path` at import time, so invoke them as files
(`python src/preprocessing/filter_sequences.py`). Documented in
`docs/computational_architecture.md`.

## 3. Data status

| Item | Status |
|---|---|
| Accession-level provenance for 7 families | present in `data/metadata/` |
| Raw FASTA/TSV | not tracked; regenerate with `scripts/download_data.py` |
| 1,300-sequence identity sample + cluster assignments | present in `data/processed/` |
| Gold panel of experimentally characterised sequences | **not yet curated** - `data/external_test/` is empty |
| Hard negatives (nuclease-dead TldR homologues) | **not yet curated** |
| Embeddings | not produced |

## 4. Verification status

| Check | Result |
|---|---|
| DOIs resolving on Crossref | 74 / 74 |
| Title mismatches against Crossref | 0 |
| Future-dated references | 0 |
| Year discrepancies (online-first vs issue) | 4, documented, not corrected |
| Reported numbers recomputed from source | 25 / 25 match |
| Smoke-test checks | 26 / 26 pass |

Details: [`docs/verification_and_reproducibility_audit.md`](docs/verification_and_reproducibility_audit.md).

## 5. Awaiting verification or action

1. **Open caspedia.org manually**; record entry count, licence, bulk download.
2. **Read ESM-C embedding dimensions** from the loaded model and fill in
   `analysis/model_comparison.csv`.
3. **Recompute clustering on the full dataset** with MMseqs2; the current
   cluster counts are a 1.5% subsample of the Cas12f1-like family.
4. **Obtain full texts** of CasPro-ESM2, TEMC-Cas and DeepCRISPR-Typer before
   making any claim about their split design.
5. **Replace the placeholder author block** in `CITATION.cff`.
6. **Implement stage orchestration** in `scripts/run_pipeline.py` beyond
   `--dry-run`.
7. **Curate the gold panel and hard negatives** into `data/external_test/`.

## 6. Planned but not implemented

- Taxonomy-held-out and length-matched control splits (designed in
  `docs/methodology.md`, no code yet).
- Abstention policy and coverage/precision reporting.
- Paired model comparison tests with Benjamini-Hochberg correction.

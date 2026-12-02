# Computational Architecture


> **Evidence tiers used throughout this repository**
> **[E]** published finding, DOI given · **[M]** measurement made in this project, code and data included · **[H]** hypothesis or interpretation of the authors, not yet demonstrated


## Where each stage runs

| Stage | Where | Approximate cost |
|---|---|---|
| UniProt download, filtering, manifest | local CPU | minutes; ~50 MB |
| MMseqs2 clustering | WSL2 or Colab | minutes |
| BLASTp, hmmbuild/hmmsearch, MAFFT | local (WSL2) or Colab | minutes to hours |
| ESM-2 35M/150M/650M embeddings | Colab A100 | tens of minutes for ~32k sequences |
| ESM-2 3B / ESM-C 600M embeddings | Colab A100, fp16 | 1-3 hours |
| Probes, metrics, bootstrap, calibration | local CPU | minutes |
| Embedding storage | - | < 1 GB for all models combined |

Reference hardware for the feasibility study: Intel i7-12700K, 16 GB RAM, no
local GPU; Google Colab Pro with an A100 80 GB for the embedding stages.

## Software

Python packages are pinned by minimum version in
[`../requirements.txt`](../requirements.txt). External binaries are **not**
pip-installable:

```bash
conda install -c bioconda mmseqs2 blast hmmer mafft
```

`python scripts/setup_environment.py` reports which Python packages and
binaries are present and exits non-zero if a required package is missing.

## Known environment constraints [M]

- **MMseqs2 and CD-HIT have no native Windows (win-64) conda build.** Run the
  clustering stage under WSL2 or on Colab. `src/clustering/run_mmseqs.py`
  checks for the binary and raises an `EnvironmentError` carrying this
  instruction rather than a confusing subprocess failure.
- **Run module scripts as files from the repository root**
  (`python src/preprocessing/filter_sequences.py`). Each runnable module
  inserts the repository root into `sys.path` at import time. In environments
  that set `PYTHONSAFEPATH`, `python -m src.<package>.<module>` fails with
  `ModuleNotFoundError: No module named 'src'` unless `PYTHONPATH` includes the
  repository root; this was observed during development.
- **Do not build a full pairwise identity matrix for the complete dataset.**
  27,370 x 27,370 in float32 is about 3.0 GB, which will not sit comfortably
  alongside the rest of the pipeline in 16 GB. Use MMseqs2 cluster output; the
  dense matrix in this repository exists only for the 1,300-sequence sample.

## Colab bottlenecks and mitigations

| Bottleneck | Mitigation |
|---|---|
| Session disconnects | embeddings are written in shards (`shard_size` in config); completed shards are skipped on re-run |
| GPU quota exhaustion | run the whole pipeline end-to-end with the 35M model first; add larger models afterwards |
| Drive I/O latency | write shards locally, sync to Drive at the end of each model |
| RAM pressure during probing | load one model's embeddings at a time via `load_embeddings` |

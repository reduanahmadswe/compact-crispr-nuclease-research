# Compact RNA-Guided Nuclease Research

**Leakage-Controlled Benchmarking of Frozen Protein Language Model
Representations for Compact RNA-Guided Nuclease Family Assignment**

A reproducible feasibility study and benchmark design for evaluating frozen
protein language model (PLM) representations against alignment and profile-HMM
baselines on compact RNA-guided nuclease family assignment, under
homology-controlled data splits.

> **This is computational research.** Nothing in this repository validates
> nuclease activity, PAM preference, editing efficiency or in vivo delivery
> capability. Every claim concerns sequence-level family-signature assignment
> and representation geometry.

**Status:** feasibility study complete and audited; benchmark pipeline
implemented but not yet run end-to-end. See
[`PROJECT_STATUS.md`](PROJECT_STATUS.md) for exactly what has and has not been
executed.

---

## Research overview

Compact effectors (Cas12f, Cas12j, TnpB, IscB, Fanzor; roughly 400-800 aa) are
pursued because Cas9 and Cas12a are too large to co-package with a promoter and
guide in an AAV vector. Recent work applies protein language models to Cas
identification and subtyping with reported accuracies of 94-99.8%. This project
asks a narrower and more answerable question: **how much of that performance
survives when homologous sequences are kept out of the test set?**

Four findings from the feasibility study shaped the design:

1. Homology-controlled PLM benchmarking is an **established 2026 template**
   (e.g. VGICs-pred, *Bioinformatics* 2026). Novelty must come from the domain,
   not the method.
2. **Experimental labels barely exist**: 14 of 27,370 Cas12f1-like UniProtKB
   entries have protein-level evidence; IscB-like has none. UniProt has no
   entries named Cas12f, Cas14, Cas12j, CasPhi or Fanzor.
3. **TnpB and Cas12f are one sequence space** - 71% median best-hit identity
   against 4-20% for every other family pair (844,350 pairwise alignments).
4. At a 30% clustering threshold, **statistical power collapses**: 1,300
   sequences give 115 clusters; TnpB-like gives 9 and IscB-like 7.

## Research objectives and questions

Full statement: [`docs/research_questions.md`](docs/research_questions.md).

- **RQ1** How large is the gap between a random split and a 30%-identity
  cluster split?
- **RQ2** Do frozen embeddings retain discriminative power below 30% identity?
- **RQ3** Does model scale or pretraining corpus change the answer?
- **RQ4** Are the probe's confidences calibrated, and does abstention help?
- **RQ5** How much of the signal is taxonomic rather than family-specific?

## Methodology

![Pipeline](figures/fig_pipeline.png)

Twelve stages, detailed in [`docs/methodology.md`](docs/methodology.md). The
distinguishing control: **profile HMMs are rebuilt from each training fold with
`hmmbuild` rather than taken from Pfam**, because the class labels are
themselves Pfam/InterPro signature memberships and using the Pfam HMMs would
test a model against the labels it produced.

## Technology stack

Python 3.11 · NumPy · pandas · scikit-learn · Biopython · Matplotlib ·
PyYAML · requests · (GPU stage) PyTorch + Transformers / fair-esm / esm ·
(external binaries) MMseqs2, BLAST+, HMMER, MAFFT

## Repository structure

```text
compact-crispr-nuclease-research/
├── README.md  LICENSE  CITATION.cff  .gitignore  requirements.txt
├── PROJECT_STATUS.md  MISSING_FILES.md
├── config/default.yaml          # all parameters; override with --config
├── docs/                        # 14 documents incl. the verification audit
├── data/
│   ├── metadata/                # accession-level provenance + manifests (tracked)
│   ├── processed/               # identity sample + cluster assignments (tracked)
│   ├── raw/                     # UniProt downloads (NOT tracked)
│   └── external_test/           # gold panel (to be curated)
├── literature/                  # literature_corpus.csv + references.bib
├── analysis/                    # 9 audited result tables
├── figures/                     # 4 figures from the feasibility study
├── src/                         # 9 packages (see below)
├── notebooks/                   # 7 notebooks (not executed)
├── scripts/                     # setup_environment, download_data, run_pipeline
├── tests/smoke_test.py          # 26 checks, all passing
└── results/                     # tables, plots, reports (populated by the pipeline)
```

`src/` contains `data_collection`, `preprocessing`, `sequence_analysis`,
`clustering`, `embedding_extraction`, `baselines`, `classification`,
`evaluation` and `visualization`.

## Installation

```bash
git clone <your-fork-url> compact-crispr-nuclease-research
cd compact-crispr-nuclease-research
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python scripts/setup_environment.py                     # reports what is present
```

External binaries are not pip-installable:

```bash
conda install -c bioconda mmseqs2 blast hmmer mafft
```

**Windows note:** MMseqs2 has no native win-64 build. Run the clustering stage
under WSL2 or on Colab.

## Dataset acquisition

Sequence data is **not** redistributed here. Reproduce it:

```bash
python scripts/download_data.py
```

This writes `data/raw/<family>.{tsv,fasta}` plus
`data/metadata/download_manifest.json` recording the resolved URL, the UniProt
release, the retrieval timestamp and a sha256 per file. The release observed
during the feasibility study was **2026_04**.

## Running the pipeline

```bash
python scripts/run_pipeline.py --dry-run          # show each stage and its state
python src/data_collection/fetch_uniprot.py
python src/preprocessing/filter_sequences.py
python src/clustering/run_mmseqs.py --fasta data/processed/sequences_filtered.fasta
python src/clustering/make_splits.py --sequences data/processed/sequences_filtered.csv \
                                     --clusters data/processed/clusters_cluster.tsv
```

Run module scripts **as files from the repository root**. Every script accepts
`--config`, `--seed` and `--out`.

## Expected outputs

| Path | Produced by |
|---|---|
| `data/processed/sequences_filtered.{csv,fasta}`, `exclusion_log.csv` | preprocessing |
| `data/processed/clusters_cluster.tsv`, `splits.csv` | clustering |
| `data/processed/embeddings/*.npz` | embedding extraction |
| `results/tables/stratified_results.csv` | evaluation |
| `results/plots/*.png` | visualisation |

## Reproducibility

- Every parameter is in `config/default.yaml`; seeds are explicit and overridable.
- Data provenance (URL, release, timestamp, sha256) is recorded automatically.
- `tests/smoke_test.py` runs 26 checks over the stages that need no external
  binary or GPU; all pass.
- All 74 references were confirmed to resolve on Crossref, and 25 reported
  numbers were recomputed from source files with zero mismatches. See
  [`docs/verification_and_reproducibility_audit.md`](docs/verification_and_reproducibility_audit.md).

## Limitations

The identity measurements are a 1,300-sequence subsample and must be recomputed
at full scale; silver labels are signature memberships rather than functional
annotations; CasPEDIA could not be reached from the study environment; three of
five competing classifiers have no open full text, so their split design cannot
be confirmed either way. Full list:
[`docs/limitations_and_risks.md`](docs/limitations_and_risks.md).

## Citation

See [`CITATION.cff`](CITATION.cff) — **replace the placeholder author block
with your own details before publishing.** Please also cite the underlying data
resources listed in
[`docs/data_licensing_and_attribution.md`](docs/data_licensing_and_attribution.md).

## License

MIT for the original code, documentation, derived tables and figures. Third-party
data and model weights keep their own licences; see [`LICENSE`](LICENSE).

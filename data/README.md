# Data Directory

| Folder | Contents | Tracked in git? |
|---|---|---|
| `raw/` | UniProtKB TSV and FASTA downloads, one pair per family | no - re-create with `scripts/download_data.py` |
| `processed/` | filtered sequences, exclusion log, cluster assignments, split files, embedding shards | mostly no; two small derived files are tracked |
| `external_test/` | the hand-curated gold panel of experimentally characterised sequences | yes, once curated |
| `metadata/` | accession-level provenance, download manifest, file manifest | yes |

## Files that ARE tracked

- `metadata/<family>_accessions.tsv` - accession, length, reviewed status,
  protein-existence level and organism for every entry in each family.
  **No sequences**, so the files stay small and the provenance of every count
  in `analysis/dataset_feasibility.csv` remains auditable.
- `metadata/file_manifest.json` - sha256 of every file carried over from the
  feasibility study.
- `metadata/download_manifest.json` - written by `scripts/download_data.py`:
  resolved URL, UniProt release, retrieval timestamp and sha256 per download.
- `processed/identity_sample_1300.csv` - the 1,300 sequences used for the
  pairwise identity measurement. Tracked **with** sequences because it is the
  literal input to a reported result.
- `processed/identity_sample_1300_clusters.csv` - greedy cluster assignments
  for that sample at 90/70/50/40/30% identity.

## Reproducing the raw data

```bash
python scripts/download_data.py                  # all families in config/default.yaml
python src/preprocessing/filter_sequences.py     # writes processed/ + exclusion_log.csv
```

The UniProt release observed during the feasibility study was **2026_04**.
A later release will give slightly different counts; that is expected, and the
manifest is what makes the difference visible.

## Licensing

UniProtKB data is CC BY 4.0. See
[`../docs/data_licensing_and_attribution.md`](../docs/data_licensing_and_attribution.md).

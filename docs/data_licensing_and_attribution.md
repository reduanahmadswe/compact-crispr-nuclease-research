# Data Licensing and Attribution


> **Evidence tiers used throughout this repository**
> **[E]** published finding, DOI given · **[M]** measurement made in this project, code and data included · **[H]** hypothesis or interpretation of the authors, not yet demonstrated


## What this repository redistributes, and what it does not

| Content | In the repository? | Licence / terms |
|---|---|---|
| Source code, docs, notebooks | yes | MIT (see [`../LICENSE`](../LICENSE)) |
| Derived analysis tables (`analysis/*.csv`) | yes | MIT, as original derived work |
| Figures (`figures/*.png`) | yes | MIT, as original derived work |
| Accession-level provenance (`data/metadata/*_accessions.tsv`) | yes - accessions, lengths, evidence levels and organism names only, **no sequences** | derived from UniProtKB (CC BY 4.0) |
| UniProtKB sequences (FASTA) | **no** | CC BY 4.0; re-download with `scripts/download_data.py` |
| 1,300-sequence identity sample (`data/processed/identity_sample_1300.csv`) | yes - contains sequences | derived from UniProtKB (CC BY 4.0); retained because it is the exact input to a reported measurement |
| InterPro / Pfam signatures | no | CC0 1.0, EMBL-EBI |
| CasPEDIA content | no | see caspedia.org |
| Model weights | no | ESM-2 MIT (Meta AI); ESM-C repository carries `mit` and `other` tags; ProtT5 see Rostlab repository |
| Bibliographic metadata | yes, as a derived table | from PubMed/NCBI, Crossref, OpenAlex |

## Why sequences are not redistributed

Two reasons. First, size: the full family set is roughly 18 MB of FASTA and
would grow with every release. Second, reproducibility: freezing a copy here
would hide which UniProt release a result came from. `scripts/download_data.py`
re-creates the dataset and records the release in
`data/metadata/download_manifest.json`. The release observed during this study
was **2026_04**.

The 1,300-sequence sample is the single exception, because it is the literal
input to the identity measurement reported in
[`dataset_feasibility.md`](dataset_feasibility.md) and a reader cannot check
that number without it.

## Required attributions

- **UniProt Consortium.** UniProt: the Universal Protein Knowledgebase in 2025.
  *Nucleic Acids Research*. doi:10.1093/nar/gkae1010
- **InterPro.** InterPro: the protein sequence classification resource in 2025.
  doi:10.1093/nar/gkae1082
- **Pfam.** The Pfam protein families database: embracing AI/ML.
  doi:10.1093/nar/gkae997
- **MMseqs2** doi:10.1038/nbt.3988 · **CD-HIT** doi:10.1093/bioinformatics/bts565
  · **HMMER** doi:10.1371/journal.pcbi.1002195 · **BLAST+** doi:10.1186/1471-2105-10-421
- **ESM-2** doi:10.1126/science.ade2574 · **ProtTrans** doi:10.1109/tpami.2021.3095381
  · **ESM-C** doi:10.1038/s41592-026-03050-9
- **CasPEDIA** doi:10.1093/nar/gkad890

Full records with URLs: [`../literature/literature_corpus.csv`](../literature/literature_corpus.csv).

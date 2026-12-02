# Literature

| File | Contents |
|---|---|
| `literature_corpus.csv` | 74 records: theme, title, first author, author count, year, venue, DOI, URL, PMID, retrieval source, relevance note |
| `references.bib` | BibTeX generated from the CSV - do not hand-edit, regenerate |

## Provenance

Every record was retrieved from the PubMed E-utilities API or the OpenAlex API.
No reference, DOI, author or venue was typed by hand. The corpus was screened
from 259 unique PubMed records across 21 query clusters and 350 OpenAlex
candidate records across 14 queries.

## Verification

All 74 DOIs were independently confirmed to resolve on Crossref, with title
similarity above 0.85 in every case. Four entries have a one-year difference
between the PubMed publication year and the Crossref `issued` year
(online-first versus issue date); both are recorded in
[`../analysis/doi_crossref_audit.csv`](../analysis/doi_crossref_audit.csv) and
neither was silently corrected. Details:
[`../docs/verification_and_reproducibility_audit.md`](../docs/verification_and_reproducibility_audit.md).

## Theme breakdown

| Theme | n |
|---|---:|
| compact-nuclease | 22 |
| plm-crispr | 14 |
| plm-core | 10 |
| homology-leakage | 7 |
| database | 6 |
| tool | 6 |
| remote-homology | 5 |
| uncertainty | 2 |
| plm-confound | 2 |

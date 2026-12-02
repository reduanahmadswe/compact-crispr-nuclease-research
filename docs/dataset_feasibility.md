# Dataset Feasibility Report


> **Evidence tiers used throughout this repository**
> **[E]** published finding, DOI given · **[M]** measurement made in this project, code and data included · **[H]** hypothesis or interpretation of the authors, not yet demonstrated


All counts were retrieved from the UniProt REST and InterPro APIs on
**2 December 2026**. The server reported **UniProt release 2026_04**
(captured automatically by `scripts/download_data.py`, which records the
`X-UniProt-Release` header in the download manifest).
Machine-readable table with the exact query strings:
[`../analysis/dataset_feasibility.csv`](../analysis/dataset_feasibility.csv).

## Sequence availability versus evidence quality [M]

| Family (InterPro) | UniProtKB entries | Reviewed | Evidence at protein level | Inferred / Predicted | Fragments | Median length |
|---|---:|---:|---:|---:|---:|---:|
| Cas12f1-like TNB domain (IPR010095) | 27,370 | 27 | **14** | 19,108 / 8,246 | 2,104 | 394 aa |
| Cas9 (IPR028629) | 1,679 | 13 | 21 | 1,420 / 238 | 14 | 1,203 aa |
| IscB-like (IPR047693) | 1,247 | 0 | **0** | 18 / 1,228 | 48 | 429 aa |
| TnpB-like (IPR053522) | 1,193 | 1 | **1** | 1,184 / 8 | 30 | 373 aa |
| Cas12k (IPR049868) | 101 | 0 | 2 | 0 / 99 | 1 | 637 aa |
| Cas12a (IPR027620) | 66 | 2 | 6 | 1 / 59 | 0 | 1,268 aa |
| Cas12b (IPR053603) | 21 | 1 | 1 | 0 / 20 | 0 | 1,108 aa |

![Availability versus evidence](../figures/fig_family_availability.png)

Further observations on annotation quality [M]:

- 27,295 of the 27,370 IPR010095 entries carry **annotation score 1 of 5**.
- By protein name, 20,645 of them are simply "Transposase", "Putative
  transposase" or "IS605 OrfB family"; only 1,822 contain the string "Cas12f",
  and that comes from the automatic rule "Cas12f1-like TNB domain-containing
  protein".
- UniProt `protein_name` searches return **0** entries for `Cas12f`, `Cas14`,
  `Cas12j`, `CasPhi` and `Fanzor`; `TnpB` returns 10,901 (13 reviewed) and
  `IscB` returns 238 (0 reviewed).
- Pfam: PF01385 (OrfB_IS605) 20,417 entries; PF07282 (OrfB_Zn_ribbon) 26,191.
- **InterPro has no entry for Cas12j/CasPhi or Fanzor**, so those families
  cannot be retrieved by signature at all and would have to be curated by hand
  from the literature or NCBI.

### Reported count discrepancy, stated openly

The InterPro protein-count endpoint returns 16,700 UniProtKB proteins for
IPR010095, whereas the UniProt query `(xref:interpro-IPR010095)` returns 27,370.
The most likely cause is release desynchronisation between the two services.
Both numbers are reported; any manuscript must state which service and which
release it used.

## Consequence for study design

A supervised study of **function** is not supportable from these resources. The
design therefore distinguishes two label tiers and never conflates them:

- **Silver labels** - InterPro signature membership. Plentiful, but
  electronically inferred. They are labels of *signature assignment*, not of
  function.
- **Gold panel** - a small, hand-curated set of experimentally characterised
  sequences taken from the primary literature (Xin 2022 Cas12f orthologs;
  Sharrar 2023; Guan 2026; Xiang 2024 TnpB; Yan 2024 IscB; Thornton 2025),
  used **only** as an external test set.
- **Hard negatives** - nuclease-dead exapted TnpB homologues (TldR, Wiegand
  2024) and IS200/IS605 transposases with no known RNA-guided activity.

## CasPEDIA: not independently verified

CasPEDIA (Adler et al., *NAR* 2024, doi:10.1093/nar/gkad890) is the only
curated **functional** classification covering class 2 Cas enzymes plus IscB
and TnpB. The publication describes "hundreds of" enzymes across 27
phylogenetic groups. **caspedia.org and www.caspedia.org could not be reached
from the environment in which this feasibility study was run**, so the entry
count, licence and bulk-download availability were not confirmed. This is an
open item in [`../PROJECT_STATUS.md`](../PROJECT_STATUS.md) and must be
resolved manually before the gold panel is finalised.

## Redundancy and the cross-family continuum [M]

844,350 pairwise local alignments (BLOSUM62, blastp scoring, identity
normalised by the shorter sequence) over 1,300 non-fragment sequences.
Reproduce with [`../src/sequence_analysis/pairwise_identity.py`](../src/sequence_analysis/pairwise_identity.py)
(seed 0).

![Clustering collapse and cross-family identity](../figures/fig_redundancy_identity.png)

Cluster counts ([`../analysis/redundancy_report.csv`](../analysis/redundancy_report.csv)):

| Threshold | Total (n=1,300) | Cas12f1-like (400) | TnpB-like (299) | IscB-like (298) | Cas9 (120) |
|---:|---:|---:|---:|---:|---:|
| 90% | 1,114 | 384 | 217 | 248 | 119 |
| 70% | 760 | 309 | 95 | 151 | 108 |
| 50% | 369 | 180 | 25 | 37 | 64 |
| 40% | 223 | 126 | 9 | 16 | 42 |
| **30%** | **115** | **77** | **9** | **7** | **19** |

Cross-family median best-hit identity
([`../analysis/cross_family_identity.csv`](../analysis/cross_family_identity.csv)):
TnpB-like to Cas12f1-like is **71.0%**; Cas12f1-like to TnpB-like is 32.1%
(asymmetric because the Cas12f1-like set is far larger and more diverse). All
other pairs fall between 4% and 20%.

**Limitation.** These are subsample measurements. Only 400 of 27,370
Cas12f1-like sequences (1.5%) were drawn, so the cluster counts must not be
extrapolated to the full family; they must be recomputed with MMseqs2 on the
complete set. The cross-family comparison is more robust to subsampling than
the cluster counts, but it too should be repeated at full scale.

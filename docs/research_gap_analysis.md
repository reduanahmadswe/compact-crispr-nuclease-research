# Research Gap Analysis


> **Evidence tiers used throughout this repository**
> **[E]** published finding, DOI given · **[M]** measurement made in this project, code and data included · **[H]** hypothesis or interpretation of the authors, not yet demonstrated


Full table with evidence per row:
[`../analysis/gap_verification.csv`](../analysis/gap_verification.csv).

## How the gaps were tested

Three complementary searches were run rather than a single keyword query, because
an absence of hits for a narrow phrase is weak evidence of novelty:

1. **Broad retrieval.** 21 PubMed query clusters (259 unique PMIDs) and 14
   OpenAlex queries (350 candidate records) across compact nucleases, PLMs and
   their intersection.
2. **Targeted negative evidence.** Nine PubMed queries aimed directly at the
   proposed gap (e.g. `Cas12f protein language model embedding`,
   `Cas protein classification homology aware split benchmark`) - all returned
   zero hits, which is weak evidence because PubMed ANDs every term.
3. **Boolean title/abstract search on OpenAlex**, which is the decisive test:
   `(Cas12f OR TnpB OR IscB OR Cas12j OR Fanzor) AND ("protein language model"
   OR "language model" OR embedding)` returns 8 works;
   `"protein language model" AND ("homology-aware" OR "homology-controlled" OR
   "homology leakage")` returns 33.

## Summary of status

| Research area | Status | Basis |
|---|---|---|
| Leakage control in PLM-based Cas classification | **verified-open**, with an audit caveat | LSRMT full text (PMC13816680) describes only class-stratified 10-fold CV; three of five competitor papers have no open full text, so their split design **cannot be confirmed either way** |
| Homology-controlled PLM benchmarking in general | **closed** | 33 OpenAlex hits incl. VGICs-pred in *Bioinformatics* 2026 |
| That protocol applied to compact RNA-guided nucleases | **verified-open (primary gap)** | 0 PubMed hits; only off-target OpenAlex hits plus one non-peer-reviewed Zenodo deposit |
| Experimentally grounded functional labels | **feasibility blocker** | UniProt evidence-level counts, see [dataset_feasibility.md](dataset_feasibility.md) |
| Label circularity between InterPro labels and an HMMER baseline | **[H] authors' interpretation** | no reviewed Cas-classifier paper found that rebuilds HMMs per fold |
| Calibration and uncertainty reporting for Cas predictors | **verified-open (secondary)** | competitor abstracts report accuracy/MCC only |
| Taxonomic confounding | **verified-open (secondary)** | no Cas work found that controls for taxonomy |

## Partial prior art that must be cited

A Zenodo deposit, *"Protein Language Model-Based Prediction and Structure-Guided
Analysis of Synthetic TnpB Nucleases"* (10.5281/zenodo.24298188, 2026), applies
ESM-2 embeddings to a REC-versus-NUC **domain** classifier for synthetic TnpB.
It is a dataset deposit rather than a peer-reviewed study and addresses a
different question, but it is the closest existing work and omitting it would
overstate the novelty of this project.

A second relevant non-peer-reviewed deposit, *"The Homology Cliff in Frozen
Protein Language Models"* (10.5281/zenodo.20143142, 2026), reports a
calibration collapse from ECE 0.069 to 0.294 moving from close to distant
sequence strata. It supports the motivation for RQ4 and should be cited as a
preprint-grade source.

## Honest novelty statement for the manuscript

> The protocol is not new. Its application to the TnpB-Cas12f-IscB region is,
> and that region is unusually informative because its family boundaries are
> polyphyletic and shallow. The de-novo per-fold HMM control and the use of
> exapted nuclease-dead homologues as hard negatives are, to our knowledge,
> not present in the existing Cas-classification literature. **[H]**

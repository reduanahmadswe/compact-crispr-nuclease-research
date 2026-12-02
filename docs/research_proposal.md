# Research Proposal

**Leakage-Controlled Benchmarking of Frozen Protein Language Model
Representations for Compact RNA-Guided Nuclease Family Assignment**


> **Evidence tiers used throughout this repository**
> **[E]** published finding, DOI given · **[M]** measurement made in this project, code and data included · **[H]** hypothesis or interpretation of the authors, not yet demonstrated


This document is the English proposal. The original Bengali feasibility report
that produced the evidence is preserved verbatim at
[`research_proposal_bengali.md`](research_proposal_bengali.md). Where the two
differ in wording, the evidence tables in `analysis/` are authoritative.

## 1. Background

Compact RNA-guided nucleases - Cas12f, Cas12j, TnpB, IscB and Fanzor - are
pursued because the standard class 2 effectors are too large to co-package with
a promoter and guide inside an AAV vector. The computational question is
whether modern protein language models can recognise and organise these
proteins from sequence alone better than the alignment methods that have served
this purpose for two decades.

## 2. Why the original topic was changed

The project began as deep-learning-guided *engineering* of compact nucleases
for *in vivo delivery*. Both of those are claims about molecular behaviour in
living cells. No sequence model establishes them, and the research setting
(no laboratory) cannot test them. Retaining that framing would have guaranteed
either an unsupported conclusion or an unfinishable project.

## 3. Evidence that shaped the final design

See [executive_summary.md](executive_summary.md) for the four findings in
brief, [dataset_feasibility.md](dataset_feasibility.md) for the counts and
[research_gap_analysis.md](research_gap_analysis.md) for how the gap was
tested. In short: the method is not novel, the functional labels do not exist,
TnpB and Cas12f are one sequence space at 71% median identity, and clustering
at 30% leaves single-digit cluster counts for two families.

## 4. Research questions

Stated in full in [research_questions.md](research_questions.md): the size of
the leakage effect (RQ1), whether frozen representations survive below 30%
identity (RQ2), the role of model scale and corpus (RQ3), calibration and
abstention (RQ4), and taxonomic confounding (RQ5).

## 5. Data

UniProtKB retrieved by InterPro signature, release 2026_04 at the time of the
feasibility study; silver labels from signatures, a hand-curated gold panel
from the primary literature, and nuclease-dead exapted TnpB homologues as hard
negatives. Sequences are not redistributed; `scripts/download_data.py`
reproduces them with a provenance manifest.

## 6. Method

Twelve stages, from provenance-recorded acquisition through identity-stratified
evaluation with cluster-level bootstrap intervals and a calibration layer. The
distinguishing control is that profile HMMs are rebuilt from each training fold
instead of taken from Pfam, because the labels are themselves Pfam-derived.
Full detail in [methodology.md](methodology.md).

## 7. Expected contributions

1. A quantitative estimate of how much apparent performance in compact-nuclease
   family assignment is attributable to homology leakage.
2. A reusable, provenance-complete benchmark with both controlled and leaky
   splits released together.
3. A protocol for removing label circularity in signature-labelled protein
   classification benchmarks. **[H]**
4. The first calibration and abstention report for this protein group. **[H]**
5. A sequence-level characterisation of the TnpB-Cas12f continuum and what it
   implies for anyone treating these as separate classes. **[M]**

A null or corrective outcome - the PLM advantage largely vanishing under
homology control - is an acceptable and publishable result, and the study is
designed so that it can be reported as such.

## 8. Resources

Intel i7-12700K with 16 GB RAM for everything except embedding extraction,
which runs on a Colab Pro A100. Total embedding storage under 1 GB. See
[computational_architecture.md](computational_architecture.md).

## 9. Timeline

Nine months with four gates; no model is run before the dataset and splits are
frozen, and neither is touched after results are locked. See
[project_roadmap.md](project_roadmap.md).

## 10. Limitations

Enumerated in [limitations_and_risks.md](limitations_and_risks.md). The
binding one: silver labels are signature memberships, so even a perfect score
would demonstrate recovery of a signature definition, not biological function.

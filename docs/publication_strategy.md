# Publication Strategy


> **Evidence tiers used throughout this repository**
> **[E]** published finding, DOI given · **[M]** measurement made in this project, code and data included · **[H]** hypothesis or interpretation of the authors, not yet demonstrated


> **No statement here is a prediction of acceptance.** Indexing remarks are
> verifiable only in the weak sense that papers from these venues were
> retrieved through the PubMed API during this study.

| Venue | Scope fit | Article type | Assessment |
|---|---|---|---|
| Bioinformatics Advances / NAR Genomics & Bioinformatics | high | application note or original | receptive to benchmarks and corrective results; the most realistic first target |
| BMC Bioinformatics | high | research article | routinely publishes methodology-plus-benchmark work |
| Frontiers in Bioinformatics | high | original or perspective | 2026 work on leakage and failure modes appeared here |
| Bioinformatics (Oxford) | medium-high | original paper | VGICs-pred was published here, so the scope matches, but competition is strong and a sharper novelty claim is needed |
| Briefings in Bioinformatics | medium | review or benchmark | usually expects broader comparative scope than a single family |
| PLOS Computational Biology | medium-low | research article | expects a biological insight claim, which this scope deliberately avoids |
| IEEE BIBM | medium | full conference paper | fast turnaround; reasonable practice venue for a first submission |

## What to lead with [H]

The strongest contributions are not a high accuracy number:

1. The measured 71% median cross-family identity between TnpB-like and
   Cas12f1-like sequences, which reframes the classification task itself.
2. The magnitude of the gap between the leaky and controlled splits.
3. The de-novo per-fold HMM protocol that removes label circularity.

If the outcome is that the PLM advantage largely disappears under homology
control, that is a publishable corrective result and should be written up as
one rather than buried.

## Required framing in the introduction

Cite VGICs-pred, Protify and the homology-leakage literature explicitly and
state plainly that the protocol is established. Claiming methodological
novelty against this background is the most likely cause of desk rejection.

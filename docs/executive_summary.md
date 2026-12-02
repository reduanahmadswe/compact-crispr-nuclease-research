# Executive Summary


> **Evidence tiers used throughout this repository**
> **[E]** published finding, DOI given · **[M]** measurement made in this project, code and data included · **[H]** hypothesis or interpretation of the authors, not yet demonstrated


## The problem with the original framing

This project began as *"Deep Learning-Guided Engineering of Compact RNA-Guided
Nucleases for In Vivo Delivery"*. That framing is not achievable without a
laboratory: "engineering" and "in vivo delivery" are claims about molecular
behaviour in cells, and no sequence model can establish them. The work was
therefore narrowed to a question that sequence data can actually answer.

**Current title.** *Leakage-Controlled Benchmarking of Frozen Protein Language
Model Representations for Compact RNA-Guided Nuclease Family Assignment.*

## Four findings that shaped the design

**1. The methodological novelty is already gone. [E]**
Homology-controlled benchmarking of protein language models (PLMs) is an
established 2026 template. VGICs-pred (*Bioinformatics* 2026,
doi:10.1093/bioinformatics/btag869) combines ProtT5 embeddings with an MLP
classifier under cluster-aware homology control and compares against a BLAST
top-hit baseline - essentially the design one would propose here, applied to a
different protein family. Novelty must therefore be argued from the domain and
from the circularity control described below, never from the method itself.

**2. Experimentally characterised labels for compact nucleases barely exist. [M]**
Of the 27,370 UniProtKB entries carrying the Cas12f1-like TNB domain
(InterPro IPR010095), **14** have evidence at protein level and 27 are
reviewed; 27,295 carry annotation score 1/5. IscB-like (IPR047693) has 1,247
entries with **zero** reviewed and **zero** protein-level entries. UniProt
returns **no** entries named `Cas12f`, `Cas14`, `Cas12j`, `Cas-phi` or
`Fanzor`. A supervised study of *function* is therefore not supportable; the
labels available are signature-derived, not experimental.

**3. TnpB and Cas12f are not separable families. [M]**
Across 844,350 pairwise local alignments of 1,300 sampled sequences, TnpB-like
sequences have a **median best-hit identity of 71%** to the Cas12f1-like set,
while every other family pair sits between 4% and 20%. Treating "Cas12f vs
TnpB" as a two-class problem is ill-posed under homology control. This is the
sequence-level counterpart of the evolutionary result that type V CRISPR
effectors arose from TnpB on roughly 50 independent occasions
(doi:10.1073/pnas.2308224120).

**4. Statistical power collapses at the thresholds rigour requires. [M]**
Clustering the 1,300-sequence sample at 30% identity leaves 115 clusters;
TnpB-like drops from 299 sequences to 9 clusters and IscB-like from 298 to 7.
Cluster-level cross-validation on those families would rest on single-digit
independent units.

## What the study will therefore do

Benchmark frozen PLM embeddings against alignment and profile-HMM baselines for
family-signature assignment, under two deliberately contrasting splits (random
versus 30%-identity cluster-level), with results reported separately within
identity strata, plus calibration and an abstention policy.

The central methodological control: **profile HMMs are rebuilt from each
training fold with `hmmbuild` rather than taken from Pfam.** Because the class
labels are themselves InterPro/Pfam signature memberships, scoring with the
Pfam HMMs would test a model against labels it generated. **[H]** We have not
found a Cas-classifier paper that applies this control.

## What this work does not claim

No result here is evidence of nuclease activity, PAM preference, editing
efficiency or in vivo delivery capability. Every claim concerns sequence-level
family-signature assignment and representation geometry.

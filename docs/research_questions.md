# Research Questions and Objectives


> **Evidence tiers used throughout this repository**
> **[E]** published finding, DOI given · **[M]** measurement made in this project, code and data included · **[H]** hypothesis or interpretation of the authors, not yet demonstrated


## Research questions

**RQ1 - How much of the reported accuracy is leakage?**
In the compact / type V region of CRISPR-associated sequence space, what is the
difference in classification performance between a random split and a
cluster-level split at 30% identity? The difference is the estimate of
leakage-driven inflation.

**RQ2 - Does the representation survive distance?**
Below 30% maximum identity to the training set, where BLASTp top-hit transfer
and de-novo profile HMMs degrade, do frozen PLM embeddings retain
discriminative power?

**RQ3 - Does scale or pretraining corpus matter?**
Does the answer change across ESM-2 at 35M, 150M and 650M parameters, and
across pretraining corpora (ESM-2 versus ESM-C versus ProtT5)?

**RQ4 - Are the confidences trustworthy?**
Within the lowest identity stratum, is the probe calibrated (expected
calibration error, reliability curve), and how much precision does an
abstention threshold recover?

**RQ5 - Is the signal taxonomic rather than functional?**
Under a taxonomy-held-out split, how much of the apparent family signal
survives? PLM embeddings are known to encode organism identity
(doi:10.1186/s12859-026-06491-3).

## Objectives

1. Build a provenance-complete dataset of compact and reference CRISPR-associated
   families from UniProtKB via InterPro signatures, with every query, release
   number and retrieval date recorded.
2. Produce two splits over the same data - cluster-level and random - and treat
   their contrast as the primary experimental manipulation.
3. Rebuild profile HMMs per training fold so the alignment baseline is not
   circular with respect to the labels.
4. Extract frozen mean-pooled embeddings from several PLMs under one declared
   long-sequence policy.
5. Report MCC, macro-F1, AUPRC and balanced accuracy within identity strata,
   with bootstrap confidence intervals resampled over clusters.
6. Report calibration and abstention behaviour alongside accuracy.
7. Release code, splits and provenance sufficient for independent replication.

## Explicit non-objectives

- No prediction of nuclease activity, PAM preference or editing efficiency.
- No generative design of new nucleases.
- No fine-tuning of a foundation model and no training of one from scratch.
- No claim that a computational result constitutes experimental validation.

# Limitations and Risks


> **Evidence tiers used throughout this repository**
> **[E]** published finding, DOI given · **[M]** measurement made in this project, code and data included · **[H]** hypothesis or interpretation of the authors, not yet demonstrated


## Risk register

| Risk | Likelihood | Impact | Contingency |
|---|---|---|---|
| CasPEDIA not bulk-downloadable | medium | smaller gold panel | curate 50-150 characterised sequences by hand from the primary literature and report the count openly |
| Too few clusters at 30% identity for usable CIs | **high** (see below) | main analysis underpowered | relax to 50% and report both; or merge nested families to reduce the class count; report "not estimable" rather than a bare point value |
| PLM-versus-baseline difference not significant | medium | no positive story | report it as an equivalence or corrective result; do not re-cut the data to find significance |
| ESM-2 1026-token limit | certain | class-dependent bias | one declared long-sequence policy for all models, plus a truncation sensitivity analysis |
| Reviewer judges the methodology unoriginal | **high** | desk rejection | state the prior art in the introduction and locate novelty in the domain and the circularity control |
| Colab quota exhausted | medium | delay | run the full pipeline with the 35M model first |
| Scope creep into generative design | medium | lost time | the non-objectives in [research_questions.md](research_questions.md) are binding |

## Acknowledged limitations of the present evidence

1. The identity measurements are **subsample-based** (1,300 of 31,677
   sequences; only 1.5% of the Cas12f1-like family). Cluster counts must not be
   extrapolated and must be recomputed with MMseqs2 on the complete set.
2. Percent identity from Biopython local alignment is **not identical** to
   MMseqs2 cluster identity; the numbers will shift somewhat.
3. Three of the five competing Cas classifiers have no open full text. Their
   split design **cannot be confirmed either way**; the manuscript must say
   "cannot be confirmed from the public record", not "did not control for
   leakage".
4. CasPEDIA figures are taken from its publication and were **not**
   independently verified.
5. Silver labels are signature memberships. Even a perfect score would
   demonstrate recovery of a signature definition, not biological function.
6. No result in this project is evidence of nuclease activity, PAM preference,
   editing efficiency or in vivo delivery capability.

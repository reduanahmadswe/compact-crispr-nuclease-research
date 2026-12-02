# Literature Review


> **Evidence tiers used throughout this repository**
> **[E]** published finding, DOI given · **[M]** measurement made in this project, code and data included · **[H]** hypothesis or interpretation of the authors, not yet demonstrated


The machine-readable corpus is [`../literature/literature_corpus.csv`](../literature/literature_corpus.csv)
(74 records) with BibTeX at [`../literature/references.bib`](../literature/references.bib).
Every record was retrieved from the PubMed or OpenAlex API; every DOI was
independently confirmed to resolve on Crossref
([`../analysis/doi_crossref_audit.csv`](../analysis/doi_crossref_audit.csv)).

## 1. Compact RNA-guided nucleases [E]

Class 2 effectors in routine use are large: Cas9 is about 1,368 aa and Cas12a
exceeds 1,200 aa, which does not fit comfortably within the ~4.7 kb AAV
packaging limit together with a promoter and guide. This drives the search for
compact effectors:

| Family | Typical size | Key references |
|---|---|---|
| Cas12f / Cas14 | ~400-700 aa | Xiao 2021 (10.1093/nar/gkab179); Wu 2021 (10.1038/s41589-021-00868-6); Xu 2021 CasMINI (10.1016/j.molcel.2021.08.008); Xin 2022 (10.1038/s41467-022-33346-1); Hino 2023 (10.1016/j.cell.2023.08.031); Guan 2026 (10.1038/s41594-026-01788-6) |
| Cas12j / CasPhi | ~700-800 aa | Pausch 2020 (10.1126/science.abb1400) |
| TnpB | ~400 aa | Karvelis 2021 (10.1038/s41586-021-04058-1); Sasnauskas 2023 (10.1038/s41586-023-05826-x); Xiang 2024 (10.1038/s41587-023-01857-x) |
| IscB / omega-RNA | ~400-500 aa | Altae-Tran 2021 (10.1126/science.abj6856); Kato 2022 (10.1038/s41467-022-34378-3); Yan 2024 (10.1038/s41589-024-01669-3) |
| Fanzor | eukaryotic TnpB descendant | Saito 2023 (10.1038/s41586-023-06356-2) |

Two results matter most for the present design. Altae-Tran et al. 2023
(10.1073/pnas.2308224120) show that type V CRISPR effectors evolved from TnpB on
roughly 50 independent occasions, with catalytic sites rearranged or inactivated
in many branches. Wiegand et al. 2024 (10.1038/s41586-024-07598-4) show that
some exapted TnpB homologues (TldR) are nuclease-dead RNA-guided transcription
factors. The "families" are therefore polyphyletic and their boundaries are
evolutionarily shallow - and the nuclease-dead homologues are biologically real
hard negatives.

## 2. Protein language models [E]

ESM-2 (Lin et al., *Science* 2023, 10.1126/science.ade2574) spans 8M to 15B
parameters with masked-language-model pretraining; Meier et al. 2021
(10.1101/2021.07.09.450648) established zero-shot variant scoring from its
likelihoods. ProtT5/ProtTrans (Elnaggar et al., *IEEE TPAMI* 2022,
10.1109/tpami.2021.3095381) provides an independently pretrained
encoder-decoder. ESM-C (*Nature Methods* 2026, 10.1038/s41592-026-03050-9) is
the current compressed-representation line; ESM3 (Hayes et al., *Science* 2025,
10.1126/science.ads0018) adds multimodal generation.

Critical context: Schmirler et al. (*Nat Commun* 2024, 10.1038/s41467-024-51844-2)
show fine-tuning outperforms frozen embeddings, which bounds what a frozen-probe
study can claim; and "Protein language models are accidental taxonomists"
(*BMC Bioinformatics* 2026, 10.1186/s12859-026-06491-3) shows embeddings encode
organism identity - a confounder for any family-level classification.

## 3. Machine learning applied to Cas proteins [E]

This is a crowded area, which the introduction of any new paper must acknowledge:

| Work | Year | Approach | Reported performance |
|---|---|---|---|
| CRISPRcasIdentifier (10.1093/gigascience/giaa062) | 2020 | HMM features + ML | - |
| CRISPRCasStack (10.1093/bib/bbac335) | 2022 | stacking ensemble | - |
| CasPro-ESM2 (10.1016/j.ijbiomac.2025.142309) | 2025 | ESM-2 + multi-scale CNN | best ACC/SP/SN/MCC on two datasets |
| TEMC-Cas (10.1021/acssynbio.5c00631) | 2025 | fine-tuned ESM + contrastive + LoRA | Cas1-Cas13 and 17 Cas12 subtypes |
| Feng et al. (10.1038/s41467-025-63160-4) | 2025 | ESM fine-tuned; 7 new Cas12a clades | CD-HIT-2D at 40% identity used for the train/validation split |
| LSRMT / FTPB (10.1109/TCBBIO.2026.3693528) | 2026 | transformer + ProtBert | 99.06-99.81% accuracy |
| DeepCRISPR-Typer (10.1021/acssynbio.6c00398) | 2026 | TEMC-Cas + targeted HMM | 94.26% on metagenomes |

Adjacent generative and engineering work - OpenCRISPR (Ruffolo et al., *Nature*
2025, 10.1038/s41586-025-09298-z) and PAM-specificity customisation (Nayfach
et al., *Nat Biotechnol* 2026, 10.1038/s41587-025-02995-0) - is out of scope
here because its claims require experimental validation.

## 4. Homology leakage and benchmarking practice [E]

The phenomenon is established and being actively closed in other domains:
Protify (10.64898/2026.11.04.764373) reports that under a homology-controlled
split of an enzyme-pH task, pooled-embedding probes collapsed to near-zero R²;
"Homology Leakage Inflates Performance on a Protein Functional-Class Benchmark"
(10.1142/s0219720026500174) re-evaluates a 40,211-sequence PDB-derived benchmark
under identity-controlled splits from 90% down to 20%; and an operational
reproducibility framework exists (10.3389/fbinf.2026.1925740). Applications of
the template in 2026 span plant lectins, CAZy families, voltage-gated ion
channels, neuropeptides and kinases.

**Implication for this project.** The general question is answered. What remains
open is its application to the compact RNA-guided nucleases, where family
boundaries are shallow (Section 1) and labels are weak (see
[dataset_feasibility.md](dataset_feasibility.md)).

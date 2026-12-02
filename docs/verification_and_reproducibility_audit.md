# Verification and Reproducibility Audit

Audit performed 2 December 2026, before the research materials were organised
into this repository. Each item is labelled **Verified**, **Needs
verification**, **Not reproducible**, **Missing evidence** or **Potential
inconsistency**. No scientific result was altered; where a discrepancy exists,
both values are reported.

---

## 1. Do the references exist? - **Verified**

All **74** entries in `literature/literature_corpus.csv` were submitted
to the Crossref REST API by DOI.

| Check | Result |
|---|---|
| DOIs that resolve on Crossref | **74 / 74** |
| Duplicate DOIs | 0 |
| Entries with a missing DOI | 0 |
| Title similarity below 0.85 against the Crossref record | **0** |

Machine-readable evidence: [`../analysis/doi_crossref_audit.csv`](../analysis/doi_crossref_audit.csv).

## 2. Is the publication metadata correct? - **Potential inconsistency (benign, documented)**

Four entries carry a publication year in the corpus that differs from the
Crossref `issued` year by one. This is the usual online-first versus issue-date
difference: the corpus year comes from PubMed's publication date, Crossref
reports first registration.

| DOI | Year in corpus (PubMed) | Crossref `issued` year |
|---|---:|---:|
| 10.1038/s41587-023-01857-x | 2024 | 2023 |
| 10.1093/nar/gkad890 | 2024 | 2023 |
| 10.1093/nar/gkz915 | 2020 | 2019 |
| 10.1038/s41587-024-02353-6 | 2025 | 2024 |

**Not corrected.** Both values are carried in the audit CSV and a note appears
in `literature/references.bib`. A manuscript should state which source its
years come from and be consistent.

## 3. Are the reported dataset counts supported? - **Verified**

Every count quoted in the documentation was recomputed from the raw UniProt
downloads rather than copied forward.

| Check | Result |
|---|---|
| Numeric claims re-derived from source files | **25** |
| Mismatches | **0** |

Covered: per-family UniProtKB entry counts, protein-level evidence counts,
cluster counts at 90/50/30% identity, per-family cluster counts for TnpB-like
and IscB-like, the TnpB-to-Cas12f1 median best-hit identity, and the total
number of pairwise alignments. Evidence:
[`../analysis/numeric_reproduction_audit.csv`](../analysis/numeric_reproduction_audit.csv).

### Known count discrepancy between two services - **Potential inconsistency**

The InterPro protein-count endpoint reports 16,700 UniProtKB proteins for
IPR010095; the UniProt query `(xref:interpro-IPR010095)` reports 27,370. Most
likely release desynchronisation. **Both are reported**; neither was silently
preferred. Any manuscript must name the service and release used.

## 4. Can the measurements be reproduced from the code? - **Verified, with one scope caveat**

The identity matrix underlying the headline 71% figure is reproducible with
[`../src/sequence_analysis/pairwise_identity.py`](../src/sequence_analysis/pairwise_identity.py)
(seed 0, Biopython `PairwiseAligner`, `scoring="blastp"`, local mode, identity
normalised by the shorter sequence).

**Caveat - how it was actually run.** During the feasibility study the
module's functions were imported and driven from an interactive kernel using a
16-process pool. The script's own `__main__` block was **not** executed as a
standalone command in that session, because the shell available at the time
did not have the interpreter on `PATH`. The computation is the same; the CLI
entry point itself is **Needs verification**.

**Scope caveat.** The measurement is a 1,300-sequence subsample of 31,677
(1.5% of the Cas12f1-like family). Cluster counts must not be extrapolated to
full families. This limitation is stated wherever the numbers appear.

## 5. Is the research gap supported by the literature review? - **Verified, with the claim narrowed**

The initial framing ("homology-aware PLM benchmarking is unexplored") was
**not** supported and was withdrawn. An OpenAlex boolean search returned 33
works, including VGICs-pred (*Bioinformatics* 2026,
doi:10.1093/bioinformatics/btag869), which uses ProtT5 embeddings with an MLP
under cluster-aware homology control against a BLAST baseline.

The surviving claim - that the protocol has not been applied to compact
RNA-guided nucleases - is supported by zero PubMed hits across nine targeted
queries and by an OpenAlex boolean search in which the only on-topic results
were two non-peer-reviewed Zenodo deposits, both of which are cited.

## 6. Are any claims stronger than the evidence? - **Three were weakened**

| Original phrasing | Problem | Current phrasing |
|---|---|---|
| "Existing Cas classifiers did not control for homology" | three of five have no open full text | "cannot be confirmed from the public record"; only LSRMT's class-stratified CV is documented, and Feng et al. **did** use CD-HIT-2D at 40% |
| "Compact nuclease families collapse to <10 clusters" | true for the subsample only | always reported with the subsample caveat and the instruction to recompute at full scale |
| "CasPEDIA contains hundreds of curated enzymes" | taken from the publication, not verified | labelled as publication-sourced and listed as an open item |

## 7. Future-dated or inconsistent references - **Verified**

The corpus contains **0** entries dated after 2026. During screening, two
candidate records carried a 2027 date (ahead-of-print assignment); neither was
selected for the corpus. The corpus spans 2009-2026.

## 8. Missing evidence - open items

| Item | Status | Required action |
|---|---|---|
| CasPEDIA entry count, licence, bulk download | **Missing evidence** | caspedia.org was unreachable from the study environment even after the domain was allowlisted; open the site manually |
| ESM-C embedding dimension and position limit | **Missing evidence** | the public `config.json` is an empty object `{}`; read from the loaded model |
| Full-dataset cluster counts | **Needs verification** | run MMseqs2 on the complete filtered set |
| Competitor split designs (CasPro-ESM2, TEMC-Cas, DeepCRISPR-Typer) | **Needs verification** | no PMC full text; request from authors or obtain the published PDFs |

## 9. Code execution status

**26/26 smoke-test checks pass** (`python tests/smoke_test.py`,
exit code 0). Per-file execution status, including the modules that were never
run, is in [`../PROJECT_STATUS.md`](../PROJECT_STATUS.md). Nothing in this
repository is described as tested unless it was actually executed.

## 10. Repository assembly validation - **Verified**

Run after the materials were organised, before packaging.

| Check | Result |
|---|---|
| Relative Markdown links resolving to an existing path | **67 / 67** |
| Embedded images resolving | **9 / 9** |
| Python files parsing without syntax error | **27 / 27** |
| Internal `src.*` imports resolving to a real module | **all** |
| Notebooks parsing as valid `nbformat` JSON | **7 / 7** |
| Required files from the agreed structure present | **all** |

### Credential scan

A scan for credential-shaped strings returned 16 matches, **all of them inside
`data/processed/identity_sample_1300.csv`** and all false positives: the
pattern `AKIA[0-9A-Z]{16}` matches any 20-residue uppercase run beginning
`AKIA`, and protein sequences are uppercase. Each match was confirmed to consist
only of the 20 standard amino acids, to contain no digit, and to sit mid-sequence
in a Cas12f1-like entry. **No credential-shaped string exists anywhere else in
the repository.** No API key, token, password or personal information is
present.

### One substantive change made during assembly

`docs/research_proposal_bengali.md` is the original Bengali report. Its 16
internal links used platform-specific artifact identifiers that would not
resolve in a Git repository; they were rewritten to repository-relative paths
and a provenance note was added at the top. **No measurement, number or
result wording was altered.**

# Nine-Month Roadmap


> **Evidence tiers used throughout this repository**
> **[E]** published finding, DOI given · **[M]** measurement made in this project, code and data included · **[H]** hypothesis or interpretation of the authors, not yet demonstrated


![Roadmap](../figures/fig_roadmap.png)

| Months | Activity | Milestone / deliverable |
|---|---|---|
| 1-1.5 | Literature consolidation; verify CasPEDIA access | verified reference library |
| 1-3 | Dataset build, filtering, provenance manifest | **G1: dataset frozen** |
| 1.5-3.5 | Curate the gold panel and hard negatives from the literature | external test set |
| 2.5-4 | MMseqs2 clustering; both controlled and leaky splits | cluster map and split files |
| 3.5-5 | De-novo profile HMMs and BLASTp baselines | **G2: baseline scores** |
| 4-5.5 | Embedding extraction on A100 | embedding shards (< 1 GB) |
| 5-7 | Probes and identity-stratified evaluation | main results table |
| 6-7.5 | Calibration, abstention, taxonomy and length controls | reliability curves, ECE |
| 6.5-8 | Statistics and error analysis | **G3: results locked** |
| 7-8.5 | Figures and manuscript draft | full draft |
| 7.5-8.5 | Reproducibility package | GitHub release + Zenodo DOI |
| 8-9 | Internal revision and submission | **G4: submitted** |

## Two rules that protect the result

1. **No model is run before G1.** The dataset and both splits are frozen first.
2. **Neither the dataset nor the splits are touched after G3.** Any change
   after results are seen converts the study into an exploratory one and must
   be reported as such.

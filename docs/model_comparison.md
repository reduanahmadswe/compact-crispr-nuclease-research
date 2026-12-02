# Pretrained Model and Baseline Comparison


> **Evidence tiers used throughout this repository**
> **[E]** published finding, DOI given · **[M]** measurement made in this project, code and data included · **[H]** hypothesis or interpretation of the authors, not yet demonstrated


Machine-readable table: [`../analysis/model_comparison.csv`](../analysis/model_comparison.csv).
Hidden sizes, layer counts and position limits were read from each model's
HuggingFace `config.json` on 2026-12-02; blanks are blanks, not guesses.

| Model | Params | Embedding dim | `max_position_embeddings` | fp16 weights | Role |
|---|---:|---:|---:|---:|---|
| ESM-2 t12 35M | 35M | 480 | 1026 | 0.07 GB | cheap scaling anchor |
| ESM-2 t30 150M | 150M | 640 | 1026 | 0.30 GB | scaling anchor |
| **ESM-2 t33 650M** | 650M | 1280 | 1026 | 1.30 GB | **primary encoder** |
| ESM-2 t36 3B | 3B | 2560 | 1026 | 6.00 GB | upper scaling point (A100 only) |
| ESM-C 300M | 300M | *not declared* | *not declared* | 0.60 GB | newer-generation encoder |
| ESM-C 600M | 600M | *not declared* | *not declared* | 1.20 GB | newer-generation encoder |
| ProtT5-XL-UniRef50 | - | 1024 | relative positions, no fixed limit | - | independent pretraining corpus |
| ProtBERT | - | 1024 | 40000 | - | encoder used by LSRMT/FTPB |
| BLASTp (BLAST+) | - | - | - | - | top-hit transfer baseline, CPU only |
| HMMER / hmmsearch | - | - | - | - | profile baseline, **rebuilt per fold** |
| k-mer composition + LR | - | - | - | - | transparent lower bound |

fp16 weight sizes are arithmetic (`params x 2 bytes`), not benchmarks.

## Three practical findings [M]

1. **The 1026-token limit is a real design constraint.** Compact families
   (medians 373-429 aa) fit; Cas9 and Cas12a (medians 1,203 and 1,268 aa) do
   not. Truncating only the large classes would bias the comparison, so the
   long-sequence policy is explicit, configured once and applied to every model
   (see [methodology.md](methodology.md) Section 6).
2. **ESM-C's public `config.json` is an empty object `{}`.** The embedding
   dimension must be read from the loaded model rather than assumed. The
   repository carries both `mit` and `other` licence tags - check the LICENSE
   file in the repository before use.
3. **Embedding storage is negligible.** Mean-pooled vectors for all 31,677
   sequences occupy 0.16 GB at dimension 1280 in float32 and 0.32 GB at
   dimension 2560. The entire downstream analysis fits in 16 GB of RAM.

## Is a trained classifier allowed?

Yes, and it is necessary. A logistic-regression or kNN probe on top of frozen
embeddings is the measuring instrument: the question "how much class
information does this representation already carry" cannot be answered without
one. This is not foundation-model training - it fits in seconds on CPU.

**Fine-tuning is deliberately excluded.** It would increase compute, and it
would change the claim from "what frozen representations contain" to "what a
tuned model can learn", which is a different and already well-studied question
(doi:10.1038/s41467-024-51844-2).

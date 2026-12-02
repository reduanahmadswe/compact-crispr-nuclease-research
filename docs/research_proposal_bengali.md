> **Note (added when the repository was assembled).** This is the original Bengali feasibility report, preserved verbatim apart from its internal links, which were rewritten from platform-specific identifiers to repository-relative paths. No measurement, number or wording of a result was changed. The English counterpart is [research_proposal.md](research_proposal.md).

# Compact RNA-Guided Nuclease-এর জন্য Pretrained Protein Language Model-এর Computational মূল্যায়ন
## একটি প্রমাণ-ভিত্তিক গবেষণা সম্ভাব্যতা প্রতিবেদন ও গবেষণা-প্রস্তাব

**প্রস্তুতির তারিখ:** ২ ডিসেম্বর ২০২৬
**প্রাপক:** Software Engineering স্নাতক গবেষক (১টি CPU workstation + Google Colab Pro A100; কোনো wet-lab নেই)

> **এই নথিতে প্রমাণের স্তর (evidence tier) চিহ্নিত করা হয়েছে:**
> **[E]** = যাচাইকৃত প্রকাশিত ফলাফল (DOI সহ); **[M]** = এই প্রতিবেদনের জন্য আমি নিজে চালানো measurement (কোড ও ডেটা সংযুক্ত); **[H]** = আমার নিজস্ব hypothesis বা interpretation, যা এখনো প্রমাণিত নয়।

---

## ১. Executive Summary

আপনার মূল প্রস্তাবিত বিষয় — *"Deep Learning–Guided Engineering of Compact RNA-Guided Nucleases for In Vivo Delivery"* — **বর্তমান আকারে বাস্তবায়নযোগ্য নয়**, কারণ "engineering" ও "in vivo delivery" শব্দ দুটি এমন দাবি তৈরি করে যা কেবল wet-lab validation দিয়েই প্রতিষ্ঠিত হয়। সেটি আপনার সীমাবদ্ধতার বাইরে। এই প্রতিবেদনে আমি বিষয়টিকে একটি **সংকীর্ণ, সম্পূর্ণ computational, এবং প্রমাণযোগ্য** রূপে রূপান্তর করেছি।

কাজ করতে গিয়ে চারটি সিদ্ধান্তমূলক তথ্য বেরিয়ে এসেছে:

1. **[E] যে methodological novelty আপনি ভাবছিলেন, সেটি আর নেই।** "Homology-aware benchmarking of protein language models" ২০২৬-এ একটি প্রতিষ্ঠিত template — এমনকি *Bioinformatics*-এ প্রকাশিত VGICs-pred (ProtT5 + MLP vs BLAST, cluster-aware homology control) প্রায় হুবহু সেই নকশা ব্যবহার করে, অন্য একটি protein family-তে। সুতরাং novelty পদ্ধতিতে নয়, **domain-এ** খুঁজতে হবে।

2. **[M] Compact nuclease-এর জন্য experimentally characterized label কার্যত নেই।** UniProtKB-তে Cas12f1-like TNB domain (IPR010095) বহনকারী ২৭,৩৭০টি entry-র মধ্যে মাত্র **১৪টির** protein-level experimental evidence আছে; IscB-like (IPR047693)-এ **০টি**। UniProt-এ `Cas12f`, `Cas14`, `Cas12j`, `Cas-phi` বা `Fanzor` নামে **একটিও** protein entry নেই। অর্থাৎ "functional characterization" ধরনের supervised design **ব্যর্থ হবে** — আপনার নিজের গবেষণা-নিয়ম ৭ ও ৮ লঙ্ঘন না করে সেটি করা যায় না।

3. **[M] TnpB ও Cas12f আলাদা "family" নয়।** আমার চালানো ৮,৪৪,৩৫০টি pairwise local alignment-এ দেখা যাচ্ছে, TnpB-like sequence-গুলোর Cas12f1-like সেটে median best-hit identity **৭১%** — অথচ অন্য সব family-জোড়ের মধ্যে তা ৪–২০%। এর মানে "Cas12f vs TnpB classification" প্রশ্নটি homology-controlled অর্থে **ill-posed**। এটি গবেষণা-প্রশ্নকেই পুনর্গঠিত করে।

4. **[M] ৩০% identity threshold-এ পরিসংখ্যানগত ক্ষমতা ধসে পড়ে।** ১,৩০০টি sequence ৩০%-এ মাত্র ১১৫টি cluster-এ নামে; TnpB-like ২৯৯ → ৯টি cluster, IscB-like ২৯৮ → ৭টি cluster। সুতরাং cluster-level cross-validation-এ কার্যকর নমুনা-সংখ্যা অত্যন্ত কম, এবং এটি অবশ্যই পূর্ণ dataset-এ পুনরায় মাপতে হবে।

**সুপারিশকৃত বিষয়:** frozen PLM embedding-এর একটি **leakage-controlled, calibration-reporting benchmark**, যেখানে baseline হিসেবে profile HMM **training fold থেকে নতুন করে তৈরি** করা হয় (label circularity ভাঙার জন্য), এবং hard negative হিসেবে nuclease-dead exapted TnpB homolog (TldR) ব্যবহৃত হয়। এটি ৬–৯ মাসে, A100-এ কয়েক ঘণ্টার GPU-তে সম্পন্ন করা সম্ভব।

**আমি প্রকাশনার কোনো নিশ্চয়তা দিচ্ছি না।** নিচে venue-গুলোর scope-fit নিয়ে যা বলা হয়েছে তা মূল্যায়ন, প্রতিশ্রুতি নয়।

---

## ২. Existing Research Landscape

### ২.১ Compact RNA-guided nuclease — জীববিজ্ঞানের দিক **[E]**

Class 2 CRISPR effector (Cas9 ≈ ১,৩৬৮ aa, Cas12a ≈ ১,২০০+ aa) AAV-এর ~৪.৭ kb packaging limit-এ আঁটে না। তাই compact effector-এর খোঁজ:

- **Cas12f / Cas14** (~৪০০–৭০০ aa) — dimerization-dependent cleavage (Xiao 2021), mammalian editing (Wu 2021), engineered CasMINI (Xu 2021), deep mutational scanning (Hino 2023), ortholog তুলনা (Guan 2026)।
- **Cas12j / CasΦ** (~৭০০–৮০০ aa) — huge phage থেকে (Pausch 2020)।
- **TnpB** (~৪০০ aa) — transposon-associated RNA-guided endonuclease (Karvelis 2021); Cas12 family-র minimal functional core (Sasnauskas 2023)।
- **IscB / ωRNA** (~৪০০–৫০০ aa) — Cas9-এর সম্ভাব্য পূর্বপুরুষ (Altae-Tran 2021; Kato 2022)।
- **Fanzor** — eukaryotic TnpB-বংশজ (Saito 2023)।

**সবচেয়ে গুরুত্বপূর্ণ evolutionary তথ্য:** Altae-Tran et al. (PNAS 2023) দেখিয়েছেন type V CRISPR effector TnpB থেকে **প্রায় ৫০ বার স্বাধীনভাবে** উদ্ভূত হয়েছে, এবং বহু শাখায় TnpB-র catalytic site পুনর্বিন্যস্ত বা নিষ্ক্রিয়। Wiegand et al. (Nature 2024) দেখিয়েছেন কিছু exapted TnpB homolog (TldR) nuclease-dead হয়ে RNA-guided transcription factor-এ পরিণত হয়েছে। অর্থাৎ **এই "family"-গুলো polyphyletic এবং তাদের সীমানা জৈবিকভাবে অগভীর** — যা পরে আমার measurement-এ সরাসরি ধরা পড়েছে।

### ২.২ Protein language model **[E]**

- **ESM-2** (Lin et al., *Science* 2023) — ৮M থেকে ১৫B; masked-LM; zero-shot variant scoring (Meier 2021)।
- **ProtT5-XL-U50 / ProtTrans** (Elnaggar, *IEEE TPAMI* 2022) — স্বতন্ত্র pretraining corpus, encoder-decoder।
- **ESM-C** (*Nature Methods* 2026, "Compressing the collective knowledge of ESM into a single protein language model") — নতুন প্রজন্ম।
- **ESM3** (Hayes, *Science* 2025) — multimodal generative।

সমালোচনামূলক দিক: Schmirler et al. (*Nat Commun* 2024) দেখিয়েছেন fine-tuning frozen embedding-এর চেয়ে ভালো করে; "Protein language models are accidental taxonomists" (*BMC Bioinformatics* 2026) দেখিয়েছে embedding-এ taxonomy encode হয় — যা family classification-এ একটি **confounder**।

### ২.৩ PLM × CRISPR — প্রতিদ্বন্দ্বী কাজ **[E]**

এই ক্ষেত্রটি **ভিড়যুক্ত**, এবং এটি আপনাকে জানা দরকার:

| কাজ | বছর | কী করেছে | রিপোর্ট করা ফল |
|---|---|---|---|
| CRISPRCasStack | 2022 | stacking ensemble, Cas identification | — |
| CasPro-ESM2 | 2025 | ESM-2 + multi-scale CNN | সর্বোচ্চ ACC/SP/SN/MCC |
| TEMC-Cas | 2025 | fine-tuned ESM + contrastive + LoRA | Cas1–Cas13 ও ১৭টি Cas12 subtype |
| Feng et al. (*Nat Commun*) | 2025 | ESM fine-tune → ৭টি নতুন Cas12a clade | CD-HIT-2D ৪০% দিয়ে split |
| LSRMT / FTPB (*IEEE TCBB*) | 2026 | transformer + ProtBert | ৯৯.০৬–৯৯.৮১% accuracy |
| DeepCRISPR-Typer | 2026 | TEMC-Cas + HMM hybrid | ৯৪.২৬% metagenome accuracy |

এছাড়া OpenCRISPR (Ruffolo, *Nature* 2025) ও PAM-specificity customization (Nayfach, *Nat Biotechnol* 2026) — তবে এগুলো generative/engineering, যা আপনার scope-এর বাইরে (wet-lab validation প্রয়োজন)।

---

## ৩. Literature Review Table

৭৪টি API-যাচাইকৃত record (PubMed ২৫৯টি + OpenAlex ৩৫০টি candidate থেকে screened) সংযুক্ত ফাইলে আছে — প্রতিটি রেকর্ডের title, author, year, venue, DOI, official URL ও relevance note সহ।

→ **literature_corpus.csv** (theme অনুযায়ী ভাগ: compact-nuclease ২২, plm-crispr ১৪, plm-core ১০, homology-leakage ৭, database ৬, tool ৬, remote-homology ৫, uncertainty ২, plm-confound ২)।

কোনো reference হাতে লেখা হয়নি; সব field API response থেকে সরাসরি নেওয়া।

---

## ৪. Verified Research Gaps

সম্পূর্ণ টেবিল → **gap_verification.csv**। সারসংক্ষেপ:

| ক্ষেত্র | অবস্থা | প্রমাণ |
|---|---|---|
| PLM-ভিত্তিক Cas classification-এ leakage control | **verified-open** (তবে ৫টির ৩টি পত্রিকার full text নেই, তাই সম্পূর্ণ audit অসম্ভব) | LSRMT-এর full text (PMC13816680)-এ কেবল *stratified* 10-fold CV; CD-HIT/MMseqs2-র উল্লেখ নেই |
| Homology-controlled PLM benchmarking (সাধারণভাবে) | **CLOSED** | OpenAlex boolean search-এ ৩৩টি কাজ; VGICs-pred (*Bioinformatics* 2026) প্রায় একই নকশা |
| Compact nuclease-এ সেটির প্রয়োগ | **verified-open — মূল gap** | PubMed targeted query-তে ০ hit; OpenAlex-এ কেবল একটি Zenodo dataset (peer-reviewed নয়) |
| Experimentally grounded functional label | **FEASIBILITY BLOCKER** | ১৪/২৭,৩৭০ protein-level evidence (নিচে §৫) |
| Label circularity (InterPro label vs HMMER baseline) | **[H] আমার interpretation** | কোনো Cas-classifier paper fold-ভিত্তিক de-novo HMM তৈরি করে না |
| Calibration/uncertainty রিপোর্টিং | **verified-open** | Cas-classifier abstract-গুলোতে কেবল accuracy/MCC |
| Taxonomic confounding | **verified-open** | "Accidental taxonomists" (*BMC Bioinformatics* 2026); কোনো Cas কাজ taxonomy control করেনি |

> **সততার সঙ্গে বলা দরকার:** আংশিক prior art আছে — Zenodo-তে *"Protein Language Model–Based Prediction and Structure-Guided Analysis of Synthetic TnpB Nucleases"* (10.5281/zenodo.24298188) ESM-2 embedding দিয়ে TnpB-র REC-vs-NUC domain classifier বানিয়েছে। এটি peer-reviewed নয় এবং ভিন্ন প্রশ্ন (intra-protein domain), কিন্তু আপনার paper-এ এটি cite করা উচিত।

---

## ৫. Public Dataset Feasibility Report

সব সংখ্যা UniProt REST ও InterPro API থেকে ২ ডিসেম্বর ২০২৬-এ সংগৃহীত। query string সহ পূর্ণ টেবিল → **dataset_feasibility.csv**।

| Family (InterPro) | UniProtKB entry | Reviewed | **Protein-level evidence** | Inferred/Predicted | Fragment | Median length |
|---|---:|---:|---:|---:|---:|---:|
| Cas12f1-like TNB domain (IPR010095) | 27,370 | 27 | **14** | 19,108 / 8,246 | 2,104 | 394 aa |
| Cas9 (IPR028629) | 1,679 | 13 | 21 | 1,420 / 238 | 14 | 1,203 aa |
| IscB-like (IPR047693) | 1,247 | 0 | **0** | 18 / 1,228 | 48 | 429 aa |
| TnpB-like (IPR053522) | 1,193 | 1 | **1** | 1,184 / 8 | 30 | 373 aa |
| Cas12k (IPR049868) | 101 | 0 | 2 | 0 / 99 | 1 | 637 aa |
| Cas12a (IPR027620) | 66 | 2 | 6 | 1 / 59 | 0 | 1,268 aa |
| Cas12b (IPR053603) | 21 | 1 | 1 | 0 / 20 | 0 | 1,108 aa |

![Sequence availability vs experimental evidence, and length regimes](../figures/fig_family_availability.png)

**আরও যা পাওয়া গেছে [M]:**

- IPR010095-এর ২৭,৩৭০টির মধ্যে **২৭,২৯৫টির annotation score ১/৫**।
- নামের বিশ্লেষণে: ২০,৬৪৫টি entry-র নাম কেবল "Transposase"/"Putative transposase"/"IS605 OrfB family"; মাত্র ১,৮২২টিতে "Cas12f" শব্দ আছে (সেটিও স্বয়ংক্রিয় "Cas12f1-like TNB domain-containing protein" নিয়ম থেকে)।
- UniProt protein_name search: `Cas12f` → **০**, `Cas14` → **০**, `Cas12j` → **০**, `CasPhi` → **০**, `Fanzor` → **০**। (`TnpB` → ১০,৯০১, যার ১৩টি reviewed; `IscB` → ২৩৮, ০টি reviewed।)
- Pfam: PF01385 (OrfB_IS605) → ২০,৪১৭; PF07282 (OrfB_Zn_ribbon) → ২৬,১৯১।
- **InterPro-তে Cas12j/CasΦ বা Fanzor-এর কোনো entry নেই** — অর্থাৎ এই দুটি family signature-ভিত্তিক retrieval-এ ধরাই পড়বে না; literature/NCBI থেকে হাতে সংগ্রহ করতে হবে।

> **একটি সংখ্যাগত অসঙ্গতি, স্বচ্ছভাবে:** InterPro-র নিজস্ব protein-count endpoint IPR010095-এর জন্য ১৬,৭০০ দেখায়, কিন্তু UniProt-এর `xref:interpro-IPR010095` query ২৭,৩৭০ দেখায়। সম্ভবত release-synchronisation-জনিত পার্থক্য। দুটোই রিপোর্ট করলাম; আপনার paper-এ কোন সংখ্যা ব্যবহার করছেন তা release version সহ লিখতে হবে।

### ৫.১ CasPEDIA — প্রধান label উৎস, কিন্তু পরীক্ষা করা যায়নি

CasPEDIA (Adler et al., *NAR* 2024, doi:10.1093/nar/gkad890) হলো একমাত্র curated **functional** classification (CasID scheme), যেখানে Cas9/Cas12/Cas13-এর পাশাপাশি IscB ও TnpB-ও আছে। প্রকাশনা অনুযায়ী এতে **২৭টি phylogenetic group জুড়ে "hundreds of" Cas enzyme** আছে। **তবে এই environment থেকে caspedia.org ও www.caspedia.org — দুটিতেই allowlist অনুমোদনের পরও সংযোগ স্থাপন করা যায়নি।** তাই আমি entry সংখ্যা, license বা download format যাচাই করতে পারিনি। **এটি আপনার প্রথম সপ্তাহের কাজ:** নিজের ব্রাউজারে CasPEDIA খুলে দেখুন কতগুলো entry আছে, bulk download আছে কিনা, এবং license কী। যদি না থাকে, gold panel আপনাকে literature থেকে হাতে তৈরি করতে হবে (§৭.২)।

### ৫.২ Redundancy ও সবচেয়ে গুরুত্বপূর্ণ measurement **[M]**

৭টি family থেকে ১,৩০০টি non-fragment sequence নিয়ে (Biopython local alignment, BLOSUM62/blastp scoring, ৮,৪৪,৩৫০টি pair) আমি প্রকৃত identity matrix গণনা করেছি।

![Clustering collapse and cross-family identity](../figures/fig_redundancy_identity.png)

**(ক) Cluster collapse** → **redundancy_report.csv**

| Identity threshold | মোট cluster (n=1,300) | Cas12f1-like (400) | TnpB-like (299) | IscB-like (298) | Cas9 (120) |
|---:|---:|---:|---:|---:|---:|
| 90% | 1,114 | 384 | 217 | 248 | 119 |
| 70% | 760 | 309 | 95 | 151 | 108 |
| 50% | 369 | 180 | 25 | 37 | 64 |
| 40% | 223 | 126 | 9 | 16 | 42 |
| **30%** | **115** | **77** | **9** | **7** | **19** |

**(খ) Cross-family median best-hit identity** → **cross_family_identity.csv**

TnpB-like → Cas12f1-like: **৭১.০%**। Cas12f1-like → TnpB-like: ৩২.১% (অসমমিত, কারণ Cas12f1-like সেটটি অনেক বড় ও বৈচিত্র্যময়)। বাকি সব জোড়: ৪–২০%।

**এর ব্যাখ্যা [H]:** এটি Altae-Tran-দের evolutionary দাবির একটি সরাসরি sequence-level নিশ্চিতকরণ। ফলাফল হলো — **"Cas12f vs TnpB" কে দুটি আলাদা শ্রেণি ধরে classification task বানানো বৈজ্ঞানিকভাবে ভুল হবে।** বরং তাদের একত্রে **একটি continuum** ধরে, এবং Cas9/Cas12a/Cas12b/Cas12k/IscB-কে পৃথক শ্রেণি ধরে কাজ করতে হবে।

> **সীমাবদ্ধতা:** এগুলো subsample-ভিত্তিক। Cas12f1-like-এর ২৭,৩৭০টির মাত্র ৪০০টি (১.৫%) নেওয়া হয়েছে, তাই পূর্ণ family-র cluster সংখ্যা অনেক বেশি হবে — এই টেবিল থেকে extrapolate করা **বৈধ নয়**। প্রকৃত প্রকল্পে MMseqs2 দিয়ে পূর্ণ সেটে পুনরায় মাপতে হবে।

---

## ৬. Pretrained Model Comparison

পূর্ণ টেবিল → **model_comparison.csv**। hidden size ও layer সংখ্যা HuggingFace `config.json` থেকে যাচাইকৃত।

| Model | Params | Emb dim | `max_position_embeddings` | fp16 ওজন | ভূমিকা |
|---|---:|---:|---:|---:|---|
| ESM-2 t12 35M | 35M | 480 | 1026 | 0.07 GB | সস্তা scaling anchor |
| ESM-2 t30 150M | 150M | 640 | 1026 | 0.30 GB | scaling anchor |
| **ESM-2 t33 650M** | 650M | 1280 | 1026 | 1.30 GB | **প্রধান encoder** |
| ESM-2 t36 3B | 3B | 2560 | 1026 | 6.00 GB | উচ্চ scaling point (A100) |
| ESM-C 300M / 600M | 300M/600M | *config.json ফাঁকা* | — | 0.6/1.2 GB | নতুন প্রজন্ম |
| ProtT5-XL-U50 | — | 1024 | relative pos. (fixed limit নেই) | — | স্বতন্ত্র corpus |
| ProtBERT | — | 1024 | 40000 | — | LSRMT/FTPB-এর encoder |
| BLASTp | — | — | — | — | top-hit baseline (CPU) |
| HMMER | — | — | — | — | profile baseline (**fold থেকে নতুন করে তৈরি**) |
| k-mer + LogisticRegression | — | — | — | — | স্বচ্ছ নিম্নসীমা |

**তিনটি ব্যবহারিক পর্যবেক্ষণ [M]:**

1. **ESM-2-এর `max_position_embeddings` = 1026** — অর্থাৎ কার্যকর সীমা ~১,০২৪ token। Cas9 (median ১,২০৩ aa) ও Cas12a (median ১,২৬৮ aa) **এই সীমা ছাড়িয়ে যায়**, কিন্তু compact family-গুলো (৩৭৩–৪২৯ aa) আরামে আঁটে। যদি বড় class-গুলোকে truncate করেন, তুলনা **systematically biased** হবে। সমাধান: হয় chunk-wise embedding averaging, নয়তো সব class-এ একই truncation নীতি প্রয়োগ করে তা স্পষ্ট ঘোষণা করা।
2. **ESM-C-র public `config.json` ফাঁকা `{}`** — embedding dimension load-time-এ model object থেকে পড়তে হবে; অনুমান করে লিখবেন না। License ট্যাগে `mit` ও `other` দুটোই আছে — ব্যবহারের আগে repo-র LICENSE পড়ুন।
3. **Storage নগণ্য:** পুরো ৩১,৬৭৭ sequence-এর mean-pooled embedding — dim 1280-এ float32 মাত্র **০.১৬ GB**, dim 2560-এ ০.৩২ GB। অর্থাৎ ১৬ GB RAM-এ সব probe কাজ local-এ চলবে।

**ছোট classifier কি লাগবে?** হ্যাঁ, এবং সেটি সমস্যা নয়। একটি logistic regression বা kNN probe frozen embedding-এর উপর বসানো **necessary**, কারণ "representation কত তথ্য ধরে রাখে" প্রশ্নের উত্তর probe ছাড়া দেওয়া যায় না। এটি foundation model training নয় — A100-এ কয়েক সেকেন্ডের কাজ, এমনকি আপনার CPU-তেও চলবে। **Fine-tuning করবেন না** — তাতে compute বাড়বে এবং frozen-representation-এর দাবিটি নষ্ট হবে।

---

## ৭. গবেষণা-দিকনির্দেশনা ও নির্বাচন

### ৭.১ ছয়টি বিকল্পের weighted scoring

Weight: novelty ২৫, dataset ২০, validity ২০, feasibility ১৫, publication ১৫, reproducibility ৫। পূর্ণ যুক্তি → **direction_scoring.csv**।

| দিক | Score | মূল্যায়ন |
|---|---:|---|
| **F. সুপারিশকৃত সমন্বয়** (নিচে) | **88.0** | D-এর নকশা + C-এর calibration + B-এর stratification + de-novo HMM + hard negative |
| D. Homology-aware benchmarking | 88.0 | নকশা নিখুঁত ও সস্তা; তবে একা হিসেবে কম প্রশ্নের উত্তর দেয় |
| C. Reliability/uncertainty analysis | 73.0 | গুরুত্বপূর্ণ, কিন্তু calibration একটি predictor-এর ধর্ম — একা paper হয় না |
| B. Cross-family generalisation | 68.0 | "cross-family" সংজ্ঞাই অস্পষ্ট যখন Cas12 ~৫০ বার TnpB থেকে এসেছে |
| A. সাধারণ model-তুলনা | 60.0 | Protify/PLMFit ইতিমধ্যে ৩২–৬১টি dataset-এ করেছে; incremental |
| E. Functional characterisation | 51.0 | **প্রত্যাখ্যাত** — label নেই (§৫); করলে নিয়ম ৭ লঙ্ঘন হবে |

### ৭.২ নির্বাচিত বিষয়

> ### প্রস্তাবিত শিরোনাম
> **"Leakage-Controlled Benchmarking of Frozen Protein Language Model Representations for Compact RNA-Guided Nuclease Family Assignment"**
>
> *(বিকল্প উপশিরোনাম: "How much of the reported accuracy survives homology control in the TnpB–Cas12f continuum?")*

**কেন এটি:** সব দাবি sequence ও signature-ভিত্তিক, কোনোটিই জৈবিক কার্যকারিতার দাবি নয়; dataset আজই ডাউনলোডযোগ্য; সম্পূর্ণ pipeline A100-এ কয়েক ঘণ্টায় চলে; এবং §৫.২-এর measurement ইতিমধ্যেই একটি নতুন, রিপোর্টযোগ্য ফলাফল দিয়েছে।

### ৭.৩ Research Questions

- **RQ1.** Compact/type-V অঞ্চলে PLM-ভিত্তিক family assignment-এর accuracy-র কত অংশ homology leakage থেকে আসে? (random split বনাম ৩০%-cluster split-এর ব্যবধান)
- **RQ2.** ৩০% identity-র নিচে, যেখানে BLASTp ও de-novo profile HMM দুর্বল হয়, frozen PLM embedding কি discriminative power ধরে রাখে?
- **RQ3.** Model scale (35M → 3B) ও pretraining corpus (ESM-2 / ESM-C / ProtT5) কি সেই উত্তর বদলায়?
- **RQ4.** নিম্ন-identity stratum-এ PLM-probe-এর confidence কি calibrated? abstention চালু করলে precision কতটা ফেরে?
- **RQ5.** এই signal-এর কতটা family-specific আর কতটা taxonomic?

**যে দাবিগুলো এই গবেষণা করবে না (স্পষ্টভাবে):** কোনো sequence-এর nuclease activity, PAM preference, editing efficiency বা in vivo delivery ক্ষমতা সম্পর্কে কোনো সিদ্ধান্ত নয়।

---

## ৮. Detailed Research Methodology

![Methodology pipeline](../figures/fig_pipeline.png)

### ধাপ ১ — Dataset acquisition
UniProt REST `stream` endpoint দিয়ে প্রতিটি InterPro signature-এর সম্পূর্ণ সেট (IPR010095, IPR053522, IPR047693, IPR028629, IPR027620, IPR053603, IPR049868)। **প্রতিটি query URL, UniProt release number ও download তারিখ একটি manifest ফাইলে লিখুন** — reproducibility-র প্রথম শর্ত।

### ধাপ ২ — Filtering
Fragment বাদ; non-standard residue (X, B, Z, J, U, O) বাদ; length window প্রতিটি class-এর ৫–৯৫ percentile থেকে নির্ধারণ (hard-coded নয়)। বাদ দেওয়া প্রতিটি sequence-এর সংখ্যা ও কারণ রিপোর্ট করুন।

### ধাপ ৩ — Label নীতি (সবচেয়ে গুরুত্বপূর্ণ)
- **Silver label** = InterPro signature membership। এগুলোকে কখনো "functional label" বলবেন না।
- **Gold panel** = literature থেকে হাতে সংগৃহীত, পরীক্ষামূলকভাবে characterized sequence (Xin 2022-র Cas12f ortholog panel; Sharrar 2023; Guan 2026; Xiang 2024-র TnpB; Yan 2024-র IscB; Thornton 2025)। সম্ভব হলে CasPEDIA CasID। এটি **শুধু external test set**, training-এ নয়।
- **Hard negative** = nuclease-dead exapted TnpB homolog (TldR, Wiegand 2024) এবং IS200/IS605 transposase যেগুলোর RNA-guided activity জানা নেই।

### ধাপ ৪ — Homology-aware split
MMseqs2 `easy-cluster`, `--min-seq-id 0.3 -c 0.8 --cov-mode 0`। **গোটা cluster** একসাথে একটি fold-এ যাবে। পাশাপাশি একটি ইচ্ছাকৃত **random (leaky) split**ও তৈরি করুন — এই দুটোর ব্যবধানই RQ1-এর উত্তর।

### ধাপ ৫ — Label circularity ভাঙা **[H, গুরুত্বপূর্ণ]**
InterPro/Pfam-এর label স্বয়ং profile HMM থেকে এসেছে। তাই Pfam-এর তৈরি HMM দিয়ে baseline বানালে **আপনি সেই model-কেই তার নিজের তৈরি label-এর বিরুদ্ধে মূল্যায়ন করছেন** — তুলনাটি circular ও অর্থহীন। সমাধান: প্রতিটি fold-এ `hmmbuild` দিয়ে **training fold-এর sequence থেকে নতুন HMM তৈরি** করুন, তারপর `hmmsearch` দিয়ে test fold-এ স্কোর করুন। এটি আমি কোনো Cas-classifier paper-এ করতে দেখিনি, এবং এটিই আপনার methodological অবদান হতে পারে।

### ধাপ ৬ — Representation
Frozen, mean-pooled per-sequence embedding (BOS/EOS বাদ দিয়ে)। ESM-2 35M/150M/650M/3B, ESM-C 300M/600M, ProtT5-XL-U50। Long sequence-এর জন্য ঘোষিত ও অভিন্ন নীতি (§৬)।

### ধাপ ৭ — Baseline
(ক) BLASTp top-hit label transfer; (খ) de-novo profile HMM; (গ) 3-mer composition + logistic regression। (গ) না থাকলে আপনি জানবেন না PLM আদৌ trivial signal-এর চেয়ে ভালো কিনা।

### ধাপ ৮ — Probe
Logistic regression (L2) ও kNN (cosine)। সব hyperparameter **training fold-এর ভেতরে** nested CV দিয়ে নির্বাচন।

### ধাপ ৯ — Confounder control
(ক) taxonomy-held-out split — test fold-এ training-এ থাকা genus অনুপস্থিত; (খ) length-matched control — class আলাদা করা যাচ্ছে শুধু দৈর্ঘ্য দিয়ে কিনা তা পরীক্ষা।

### ধাপ ১০ — Evaluation
প্রতিটি test sequence-কে training set-এর সাথে তার **সর্বোচ্চ identity** অনুযায়ী stratum-এ ফেলুন: ≥৫০%, ৩০–৫০%, <৩০%। Metric: **MCC** (প্রধান, class imbalance-সহনশীল), macro-F1, AUPRC, balanced accuracy। **Confidence interval bootstrap করুন cluster-এর উপর, sequence-এর উপর নয়** — নইলে CI কৃত্রিমভাবে সংকীর্ণ হবে।

### ধাপ ১১ — Reliability layer
Reliability diagram + Expected Calibration Error; calibrated threshold-এ abstention; model-জোড়ে paired test (McNemar বা permutation) এবং Benjamini–Hochberg correction।

### ধাপ ১২ — যেসব ফাঁদ এড়াতে হবে

| ফাঁদ | প্রতিকার |
|---|---|
| Data leakage | cluster-level split; এবং leaky split-কে *contrast* হিসেবে রিপোর্ট করা, লুকানো নয় |
| Sequence redundancy | ৩০%/৮০% coverage clustering; cluster-ভিত্তিক bootstrap |
| Label imbalance | MCC/AUPRC; stratified cluster assignment; accuracy-কে প্রধান metric না করা |
| Overfitting | শুধু probe; nested CV; test fold একবারই ব্যবহার |
| অন্যায্য তুলনা | সব model-এ অভিন্ন split, অভিন্ন truncation নীতি, অভিন্ন probe |
| Label circularity | fold থেকে de-novo HMM (ধাপ ৫) |
| Taxonomic confounding | taxonomy-held-out split |
| অসমর্থিত জৈবিক সিদ্ধান্ত | ধাপ ১২-এর reporting rule (চিত্রে বাক্সবন্দি) |

---

## ৯. Computational Architecture

| কাজ | কোথায় | আনুমানিক খরচ |
|---|---|---|
| UniProt download, filtering, manifest | **Local CPU** | মিনিট; ~৫০ MB |
| MMseqs2 clustering | **Local (Linux/WSL) বা Colab** | মিনিট — *MMseqs2/CD-HIT-এর native Windows build নেই* |
| BLASTp, hmmbuild/hmmsearch | Local বা Colab | মিনিট–ঘণ্টা |
| ESM-2 35M/150M/650M embedding | **Colab A100** | ৩১,৬৭৭ sequence-এ ~কয়েক দশ মিনিট |
| ESM-2 3B / ESM-C 600M embedding | **Colab A100** (fp16) | ~১–৩ ঘণ্টা |
| Probe, metric, bootstrap, calibration | **Local CPU** | মিনিট |
| **Embedding storage** | — | **dim 1280-এ ০.১৬ GB; সব model মিলিয়ে < ১ GB** |

**লাইব্রেরি:** `torch`, `fair-esm` অথবা `transformers`, `esm` (ESM-C), `biopython`, `scikit-learn`, `pandas`, `numpy`, `matplotlib`, `statsmodels`; CLI: `mmseqs`, `blastp`, `hmmbuild`/`hmmsearch`।

**Bottleneck ও প্রতিকার:**
- Colab session disconnect → embedding batch-wise `.npy` shard-এ লিখুন, Google Drive-এ checkpoint; কখনো এক run-এ সব না।
- Windows-এ MMseqs2 নেই → WSL2 ব্যবহার করুন, অথবা clustering ধাপটি Colab-এ চালান।
- 16 GB RAM-এ ২৭k sequence-এর full pairwise identity matrix রাখবেন না (float32-এ ২.৯ GB) — MMseqs2-এর cluster output যথেষ্ট।

---

## ১০. ৬–৯ মাসের Roadmap

![Nine-month roadmap](../figures/fig_roadmap.png)

| মাস | কাজ | Milestone / Deliverable |
|---|---|---|
| ১–১.৫ | Literature consolidation; CasPEDIA access যাচাই | যাচাইকৃত reference library |
| ১–৩ | Dataset build, filtering, provenance manifest | **G1: dataset frozen** (কোনো model চালানোর আগে) |
| ১.৫–৩.৫ | Literature থেকে gold panel + hard negative সংগ্রহ | curated external test set |
| ২.৫–৪ | MMseqs2 clustering; controlled ও leaky — দুটি split | cluster map |
| ৩.৫–৫ | De-novo HMM ও BLASTp baseline | **G2: baseline scores** |
| ৪–৫.৫ | A100-এ embedding extraction | embedding shard (<১ GB) |
| ৫–৭ | Probe + identity-stratified evaluation | প্রধান result table |
| ৬–৭.৫ | Calibration, abstention, taxonomy/length control | reliability curve, ECE |
| ৬.৫–৮ | Statistics, error analysis, failure case | **G3: results locked** |
| ৭–৮.৫ | চিত্র ও পাণ্ডুলিপি | পূর্ণ draft |
| ৭.৫–৮.৫ | GitHub + Zenodo reproducibility package | DOI সহ code+data |
| ৮–৯ | Revision ও submission | **G4: submitted** |

**নিয়ম:** G1-এর আগে কোনো model চালাবেন না, এবং G3-এর পরে dataset বা split স্পর্শ করবেন না। এটিই আপনাকে অজান্তে overfitting থেকে বাঁচাবে।

---

## ১১. Publication Strategy

> **কোনো গ্রহণযোগ্যতার নিশ্চয়তা দেওয়া হচ্ছে না।** নিচের indexing-মন্তব্যগুলো কেবল এই অর্থে যাচাইকৃত যে, এই গবেষণার সময় আমি PubMed API দিয়ে এই venue-গুলো থেকে paper retrieve করেছি।

| Venue | Scope fit | উপযুক্ত article type | মন্তব্য |
|---|---|---|---|
| **Bioinformatics Advances** / **NAR Genomics & Bioinformatics** | উচ্চ | Application note / original | benchmark ও negative result-বান্ধব; স্নাতক-স্তরের কাজের জন্য সবচেয়ে বাস্তবসম্মত লক্ষ্য |
| **BMC Bioinformatics** | উচ্চ | Research article | methodology+benchmark paper নিয়মিত প্রকাশ করে |
| **Frontiers in Bioinformatics** | উচ্চ | Original / Perspective | এই ক্ষেত্রেই leakage ও failure-mode নিয়ে ২০২৬-এর কাজ ছাপা হয়েছে |
| **Bioinformatics** (Oxford) | মাঝারি–উচ্চ | Original paper | VGICs-pred এখানেই প্রকাশিত — অর্থাৎ scope মেলে, কিন্তু প্রতিযোগিতা বেশি; শক্তিশালী novelty-দাবি লাগবে |
| **Briefings in Bioinformatics** | মাঝারি | Review / benchmark | সাধারণত ব্যাপক তুলনামূলক কাজ চায়; একটি family-ভিত্তিক benchmark কম পড়তে পারে |
| **PLOS Computational Biology** | মাঝারি–নিম্ন | Research article | জৈবিক অন্তর্দৃষ্টির দাবি চায়; আপনার scope ইচ্ছাকৃতভাবে সেটি এড়ায় |
| **IEEE BIBM** (conference) | মাঝারি | Full paper | দ্রুত turnaround; প্রথম প্রকাশনার জন্য ভালো অনুশীলন |

**কৌশলগত পরামর্শ [H]:** আপনার সবচেয়ে শক্তিশালী বিক্রয়যোগ্য উপাদান একটি উচ্চ accuracy সংখ্যা নয় — বরং (ক) §৫.২-এর ৭১% continuum measurement, (খ) leaky বনাম controlled split-এর ব্যবধান, এবং (গ) de-novo HMM দিয়ে circularity ভাঙার প্রোটোকল। যদি ফল হয় "homology control-এর পর PLM-এর সুবিধা অনেক ছোট", সেটি **একটি বৈধ ও মূল্যবান ফলাফল** — এবং Bioinformatics Advances বা Frontiers in Bioinformatics-এর মতো venue এমন negative/corrective result গ্রহণ করে।

---

## ১২. Risks, Limitations and Contingency Plan

| ঝুঁকি | সম্ভাবনা | প্রভাব | Contingency |
|---|---|---|---|
| CasPEDIA download-যোগ্য নয় | মাঝারি | gold panel ছোট হবে | literature থেকে হাতে ৫০–১৫০টি characterized sequence; সংখ্যা স্বচ্ছভাবে রিপোর্ট |
| ৩০% threshold-এ cluster সংখ্যা এত কম যে CI অর্থহীন | **উচ্চ** (§৫.২) | প্রধান বিশ্লেষণ দুর্বল | threshold ৫০%-এ শিথিল করে উভয় রিপোর্ট; অথবা nested family-গুলো একত্রিত করে শ্রেণি-সংখ্যা কমানো |
| PLM ও baseline-এর ব্যবধান পরিসংখ্যানগতভাবে অর্থহীন | মাঝারি | "ইতিবাচক" গল্প নেই | এটিকেই ফলাফল হিসেবে রিপোর্ট করুন (equivalence/negative result) — লুকাবেন না |
| ESM-2-এর 1026-token সীমা | নিশ্চিত | বড় class-এ bias | অভিন্ন truncation নীতি + chunk-averaging-এর sensitivity analysis |
| Reviewer বলবেন methodology নতুন নয় | **উচ্চ** | desk reject ঝুঁকি | ভূমিকাতেই VGICs-pred ও Protify cite করে স্পষ্ট বলুন novelty domain-এ ও circularity-protocol-এ |
| Colab কোটা শেষ | মাঝারি | বিলম্ব | ছোট model (35M/150M) দিয়ে সম্পূর্ণ pipeline আগে চালান; বড় model শেষে |
| Scope creep (generative design-এ চলে যাওয়া) | মাঝারি | সময় নষ্ট | §৭.৩-এর "যা করবে না" তালিকা মেনে চলুন |

### স্বীকৃত সীমাবদ্ধতা

1. এই প্রতিবেদনের identity measurement **subsample-ভিত্তিক** (১,৩০০/৩১,৬৭৭); পূর্ণ সেটে পুনরাবৃত্তি করতে হবে।
2. Local pairwise alignment-ভিত্তিক identity এবং MMseqs2-র cluster identity সম্পূর্ণ সমতুল্য নয়; সংখ্যা সামান্য বদলাবে।
3. পাঁচটি প্রতিদ্বন্দ্বী Cas-classifier paper-এর তিনটির full text উন্মুক্ত নয়, তাই তাদের split design **যাচাই করা যায়নি** — "তারা leakage control করেনি" বলা যাবে না, বলতে হবে "public record থেকে নিশ্চিত করা যায় না"।
4. CasPEDIA-র কোনো সংখ্যা আমি স্বাধীনভাবে যাচাই করতে পারিনি।
5. Embedding-ভিত্তিক কোনো ফলাফল **কখনোই** nuclease activity বা delivery-ক্ষমতার প্রমাণ নয়।

---

## ১৩. পরবর্তী দুই সপ্তাহের কাজ

1. CasPEDIA নিজে খুলে entry সংখ্যা, license ও bulk-download যাচাই করুন (আমি পারিনি)।
2. WSL2 বসিয়ে MMseqs2, BLAST+ ও HMMER ইনস্টল করুন।
3. §৮-এর ধাপ ১–২ চালিয়ে provenance manifest সহ dataset freeze করুন (**G1**)।
4. পূর্ণ Cas12f1-like সেটে ৩০% clustering চালিয়ে দেখুন প্রকৃত cluster সংখ্যা কত — এটিই ঠিক করবে প্রকল্পের পরিসংখ্যানগত ক্ষমতা।
5. §৫.২-এর ৭১% ফলাফলটি পূর্ণ সেটে পুনরুৎপাদন করুন; টিকে গেলে এটি আপনার paper-এর Figure 1।

---

## ১৪. References

সব entry PubMed বা OpenAlex API থেকে সরাসরি সংগৃহীত ও যাচাইকৃত (n=74)। কোনো reference, DOI বা author হাতে তৈরি করা হয়নি। মেশিন-পাঠযোগ্য পূর্ণ তালিকা (relevance note সহ) `literature_corpus.csv`-তে।


### Compact RNA-guided nuclease (জীববিজ্ঞান ও engineering)

1. Pausch et al. (2020). *CRISPR-CasΦ from huge phages is a hypercompact genome editor.* Science (New York, N.Y.). doi:[10.1126/science.abb1400](https://doi.org/10.1126/science.abb1400), PMID 32675376
2. Altae-Tran et al. (2021). *The widespread IS200/IS605 transposon family encodes diverse programmable RNA-guided endonucleases.* Science (New York, N.Y.). doi:[10.1126/science.abj6856](https://doi.org/10.1126/science.abj6856), PMID 34591643
3. Karvelis et al. (2021). *Transposon-associated TnpB is a programmable RNA-guided DNA endonuclease.* Nature. doi:[10.1038/s41586-021-04058-1](https://doi.org/10.1038/s41586-021-04058-1), PMID 34619744
4. Wu et al. (2021). *Programmed genome editing by a miniature CRISPR-Cas12f nuclease.* Nature chemical biology. doi:[10.1038/s41589-021-00868-6](https://doi.org/10.1038/s41589-021-00868-6), PMID 34475565
5. Xiao et al. (2021). *Structural basis for substrate recognition and cleavage by the dimerization-dependent CRISPR-Cas12f nuclease.* Nucleic acids research. doi:[10.1093/nar/gkab179](https://doi.org/10.1093/nar/gkab179), PMID 33764415
6. Xu et al. (2021). *Engineered miniature CRISPR-Cas system for mammalian genome regulation and editing.* Molecular cell. doi:[10.1016/j.molcel.2021.08.008](https://doi.org/10.1016/j.molcel.2021.08.008), PMID 34480847
7. Kato et al. (2022). *Structure of the IscB-ωRNA ribonucleoprotein complex, the likely ancestor of CRISPR-Cas9.* Nature communications. doi:[10.1038/s41467-022-34378-3](https://doi.org/10.1038/s41467-022-34378-3), PMID 36344504
8. Xin et al. (2022). *Comprehensive assessment of miniature CRISPR-Cas12f nucleases for gene disruption.* Nature communications. doi:[10.1038/s41467-022-33346-1](https://doi.org/10.1038/s41467-022-33346-1), PMID 36153319
9. Altae-Tran et al. (2023). *Diversity, evolution, and classification of the RNA-guided nucleases TnpB and Cas12.* Proceedings of the National Academy of Sciences of the United States of America. doi:[10.1073/pnas.2308224120](https://doi.org/10.1073/pnas.2308224120), PMID 37983496
10. Hino et al. (2023). *An AsCas12f-based compact genome-editing tool derived by deep mutational scanning and structural analysis.* Cell. doi:[10.1016/j.cell.2023.08.031](https://doi.org/10.1016/j.cell.2023.08.031), PMID 37776859
11. Saito et al. (2023). *Fanzor is a eukaryotic programmable RNA-guided endonuclease.* Nature. doi:[10.1038/s41586-023-06356-2](https://doi.org/10.1038/s41586-023-06356-2), PMID 37380027
12. Sasnauskas et al. (2023). *TnpB structure reveals minimal functional core of Cas12 nuclease family.* Nature. doi:[10.1038/s41586-023-05826-x](https://doi.org/10.1038/s41586-023-05826-x), PMID 37020015
13. Sharrar et al. (2023). *Discovery and Characterization of Novel Type V Cas12f Nucleases with Diverse Protospacer Adjacent Motif Preferences.* The CRISPR journal. doi:[10.1089/crispr.2023.0006](https://doi.org/10.1089/crispr.2023.0006), PMID 37267210
14. Sharrar et al. (2024). *Viral Delivery of Compact CRISPR-Cas12f for Gene Editing Applications.* The CRISPR journal. doi:[10.1089/crispr.2024.0010](https://doi.org/10.1089/crispr.2024.0010), PMID 38695159
15. Wiegand et al. (2024). *TnpB homologues exapted from transposons are RNA-guided transcription factors.* Nature. doi:[10.1038/s41586-024-07598-4](https://doi.org/10.1038/s41586-024-07598-4), PMID 38926585
16. Wu et al. (2024). *Biology and applications of CRISPR–Cas12 and transposon-associated homologs.* Nature Biotechnology. doi:[10.1038/s41587-024-02485-9](https://doi.org/10.1038/s41587-024-02485-9)
17. Xiang et al. (2024). *Evolutionary mining and functional characterization of TnpB nucleases identify efficient miniature genome editors.* Nature biotechnology. doi:[10.1038/s41587-023-01857-x](https://doi.org/10.1038/s41587-023-01857-x), PMID 37386294
18. Yan et al. (2024). *Assessing and engineering the IscB-ωRNA system for programmed genome editing.* Nature chemical biology. doi:[10.1038/s41589-024-01669-3](https://doi.org/10.1038/s41589-024-01669-3), PMID 38977787
19. Jin et al. (2025). *Functional RNA splitting drove the evolutionary emergence of type V CRISPR-Cas systems from transposons.* Cell. doi:[10.1016/j.cell.2025.09.004](https://doi.org/10.1016/j.cell.2025.09.004), PMID 41027434
20. Thornton et al. (2025). *Mutational scanning of TnpB reveals latent activity for genome editing.* bioRxiv : the preprint server for biology. doi:[10.1101/2025.02.11.637750](https://doi.org/10.1101/2025.02.11.637750), PMID 39990302
21. Guan et al. (2026). *Comparative characterization of Cas12f orthologs reveals mechanistic features underlying enhanced genome editing efficiency.* Nature structural & molecular biology. doi:[10.1038/s41594-026-01788-6](https://doi.org/10.1038/s41594-026-01788-6), PMID 41975095
22. Skopintsev et al. (2026). *Structure and evolution-guided design of minimal RNA-guided nucleases.* Science (New York, N.Y.). doi:[10.1126/science.aed6123](https://doi.org/10.1126/science.aed6123), PMID 42462008

### Database ও resource

23. Pourcel et al. (2020). *CRISPRCasdb a successor of CRISPRdb containing CRISPR arrays and cas genes from complete genome sequences, and tools to download and query lists of repeats and spacers.* Nucleic acids research. doi:[10.1093/nar/gkz915](https://doi.org/10.1093/nar/gkz915), PMID 31624845
24. Adler et al. (2024). *CasPEDIA Database: a functional classification system for class 2 CRISPR-Cas enzymes.* Nucleic acids research. doi:[10.1093/nar/gkad890](https://doi.org/10.1093/nar/gkad890), PMID 37889041
25. Bateman et al. (2024). *UniProt: the Universal Protein Knowledgebase in 2025.* Nucleic Acids Research. doi:[10.1093/nar/gkae1010](https://doi.org/10.1093/nar/gkae1010)
26. Blum et al. (2024). *InterPro: the protein sequence classification resource in 2025.* Nucleic Acids Research. doi:[10.1093/nar/gkae1082](https://doi.org/10.1093/nar/gkae1082)
27. Paysan‐Lafosse et al. (2024). *The Pfam protein families database: embracing AI/ML.* Nucleic Acids Research. doi:[10.1093/nar/gkae997](https://doi.org/10.1093/nar/gkae997)
28. Makarova et al. (2025). *An updated evolutionary classification of CRISPR–Cas systems including rare variants.* Nature Microbiology. doi:[10.1038/s41564-025-02180-8](https://doi.org/10.1038/s41564-025-02180-8)

### Protein language model — মূল কাজ

29. Meier et al. (2021). *Language models enable zero-shot prediction of the effects of mutations on protein function.* neural information processing systems. doi:[10.1101/2021.07.09.450648](https://doi.org/10.1101/2021.07.09.450648)
30. Elnaggar et al. (2022). *ProtTrans: Toward Understanding the Language of Life Through Self-Supervised Learning.* IEEE transactions on pattern analysis and machine intelligence. doi:[10.1109/TPAMI.2021.3095381](https://doi.org/10.1109/TPAMI.2021.3095381), PMID 34232869
31. Lin et al. (2023). *Evolutionary-scale prediction of atomic-level protein structure with a language model.* Science. doi:[10.1126/science.ade2574](https://doi.org/10.1126/science.ade2574)
32. Schmirler et al. (2024). *Fine-tuning protein language models boosts predictions across diverse tasks.* Nature communications. doi:[10.1038/s41467-024-51844-2](https://doi.org/10.1038/s41467-024-51844-2), PMID 39198457
33. Bikias et al. (2025). *PLMFit: benchmarking transfer learning with protein language models for protein engineering.* Briefings in Bioinformatics. doi:[10.1093/bib/bbaf381](https://doi.org/10.1093/bib/bbaf381)
34. Hayes et al. (2025). *Simulating 500 million years of evolution with a language model.* Science. doi:[10.1126/science.ads0018](https://doi.org/10.1126/science.ads0018)
35. Vieira et al. (2025). *Medium-sized protein language models perform well at transfer learning on realistic datasets.* Scientific Reports. doi:[10.1038/s41598-025-05674-x](https://doi.org/10.1038/s41598-025-05674-x)
36. Weissenow et al. (2025). *Are protein language models the new universal key?.* Current opinion in structural biology. doi:[10.1016/j.sbi.2025.102997](https://doi.org/10.1016/j.sbi.2025.102997), PMID 39921962
37. Dinh et al. (2026). *Compressing the collective knowledge of ESM into a single protein language model.* Nature Methods. doi:[10.1038/s41592-026-03050-9](https://doi.org/10.1038/s41592-026-03050-9)
38. May et al. (2026). *Interpreting embeddings from genome and protein language models.* Biotechnology advances. doi:[10.1016/j.biotechadv.2026.108945](https://doi.org/10.1016/j.biotechadv.2026.108945), PMID 42252067

### PLM representation-এর confounder

39. Tule et al. (2024). *Do protein language models learn phylogeny?.* Briefings in Bioinformatics. doi:[10.1093/bib/bbaf047](https://doi.org/10.1093/bib/bbaf047)
40. Hallee et al. (2026). *Protein language models are accidental taxonomists.* BMC Bioinformatics. doi:[10.1186/s12859-026-06491-3](https://doi.org/10.1186/s12859-026-06491-3)

### PLM × CRISPR (প্রতিদ্বন্দ্বী ও সংলগ্ন কাজ)

41. Padilha et al. (2020). *CRISPRcasIdentifier: Machine learning for accurate identification and classification of CRISPR-Cas systems.* GigaScience. doi:[10.1093/gigascience/giaa062](https://doi.org/10.1093/gigascience/giaa062)
42. Zhang et al. (2022). *CRISPRCasStack: a stacking strategy-based ensemble learning framework for accurate identification of Cas proteins.* Briefings in bioinformatics. doi:[10.1093/bib/bbac335](https://doi.org/10.1093/bib/bbac335), PMID 35998924
43. Hauns et al. (2024). *Deepdefense: annotation of immune systems in prokaryotes using deep learning.* GigaScience. doi:[10.1093/gigascience/giae062](https://doi.org/10.1093/gigascience/giae062), PMID 39388605
44. Li et al. (2024). *Discovering CRISPR-Cas system with self-processing pre-crRNA capability by foundation models.* Nature Communications. doi:[10.1038/s41467-024-54365-0](https://doi.org/10.1038/s41467-024-54365-0)
45. Madugula et al. (2024). *Identification of Family-Specific Features in Cas9 and Cas12 Proteins: A Machine Learning Approach Using Complete Protein Feature Spectrum.* Journal of Chemical Information and Modeling. doi:[10.1021/acs.jcim.4c00625](https://doi.org/10.1021/acs.jcim.4c00625)
46. Feng et al. (2025). *Discovery of CRISPR-Cas12a clades using a large language model.* Nature communications. doi:[10.1038/s41467-025-63160-4](https://doi.org/10.1038/s41467-025-63160-4), PMID 40849498
47. Liao et al. (2025). *TEMC-Cas: Accurate Cas Protein Classification via Combined Contrastive Learning and Protein Language Models.* ACS synthetic biology. doi:[10.1021/acssynbio.5c00631](https://doi.org/10.1021/acssynbio.5c00631), PMID 41100703
48. Ren et al. (2025). *Protein-nucleic acid language model-assisted design of precise and compact adenine base editor.* Nature communications. doi:[10.1038/s41467-025-65311-z](https://doi.org/10.1038/s41467-025-65311-z), PMID 41390734
49. Ruffolo et al. (2025). *Design of highly functional genome editors by modelling CRISPR-Cas sequences.* Nature. doi:[10.1038/s41586-025-09298-z](https://doi.org/10.1038/s41586-025-09298-z), PMID 40739342
50. Yan et al. (2025). *CasPro-ESM2: Accurate identification of Cas proteins integrating pre-trained protein language model and multi-scale convolutional neural network.* International journal of biological macromolecules. doi:[10.1016/j.ijbiomac.2025.142309](https://doi.org/10.1016/j.ijbiomac.2025.142309), PMID 40127793
51. DeWeirdt et al. (2026). *DefensePredictor: A machine learning model to discover prokaryotic immune systems.* Science (New York, N.Y.). doi:[10.1126/science.adv7924](https://doi.org/10.1126/science.adv7924), PMID 41926577
52. Nammi et al. (2026). *Robust CRISPR-Cas Protein Identification Using Max-Margin Regularized Transformer Models.* IEEE transactions on computational biology and bioinformatics. doi:[10.1109/TCBBIO.2026.3693528](https://doi.org/10.1109/TCBBIO.2026.3693528), PMID 42133523
53. Nayfach et al. (2026). *Customizing CRISPR-Cas PAM specificity with protein language models.* Nature biotechnology. doi:[10.1038/s41587-025-02995-0](https://doi.org/10.1038/s41587-025-02995-0), PMID 41629462
54. Wen et al. (2026). *DeepCRISPR-Typer: Accurate CRISPR-Cas Identification and Subtyping in Metagenomes via Integrated Deep Learning.* ACS synthetic biology. doi:[10.1021/acssynbio.6c00398](https://doi.org/10.1021/acssynbio.6c00398), PMID 42915617

### Homology leakage ও benchmarking অনুশীলন

55. Alam et al. (2026). *Homology Leakage Inflates Performance on a Protein Functional-Class Benchmark.* Journal of Bioinformatics and Computational Biology. doi:[10.1142/s0219720026500174](https://doi.org/10.1142/s0219720026500174)
56. García-Vinuesa et al. (2026). *Architectural good practices for reproducible benchmarking in protein machine learning.* Frontiers in bioinformatics. doi:[10.3389/fbinf.2026.1925740](https://doi.org/10.3389/fbinf.2026.1925740), PMID 42774223
57. Ledesma-Dominguez et al. (2026). *Epistemic blind spots in protein function prediction: uncertainty, homology bias and failure modes in deep learning models.* Frontiers in Bioinformatics. doi:[10.3389/fbinf.2026.2010708](https://doi.org/10.3389/fbinf.2026.2010708)
58. Li et al. (2026). *Evaluating Sequence Foundation Models for Insect Olfactory Gene Discovery: Failure Modes, Evidence Standards, and a Benchmark Agenda.* Insects. doi:[10.3390/insects17090928](https://doi.org/10.3390/insects17090928), PMID 42783295
59. Rafailidis et al. (2026). *Protify: A Benchmarking Platform Revealing Task Dependence and Homology Leakage in Protein Language Model Evaluation.* bioRxiv : the preprint server for biology. doi:[10.64898/2026.11.04.764373](https://doi.org/10.64898/2026.11.04.764373), PMID 43060550
60. Sathyamoorthy et al. (2026). *Protein Language Models Outperform BLAST for Evolutionarily Distant Enzymes: A Systematic Benchmark of EC Number Prediction.* bioRxiv (Cold Spring Harbor Laboratory). doi:[10.64898/2026.03.31.715487](https://doi.org/10.64898/2026.03.31.715487)
61. Wijaya et al. (2026). *MINA: Do frozen DNA encoders beat sequence composition? A homology-aware linear-probe benchmark.* bioRxiv (Cold Spring Harbor Laboratory). doi:[10.64898/2026.05.25.727711](https://doi.org/10.64898/2026.05.25.727711)

### Remote homology detection

62. Kilinc et al. (2023). *Improved global protein homolog detection with major gains in function identification.* Proceedings of the National Academy of Sciences of the United States of America. doi:[10.1073/pnas.2211823120](https://doi.org/10.1073/pnas.2211823120), PMID 36827259
63. Nallapareddy et al. (2023). *CATHe: detection of remote homologues for CATH superfamilies using embeddings from protein language models.* Bioinformatics (Oxford, England). doi:[10.1093/bioinformatics/btad029](https://doi.org/10.1093/bioinformatics/btad029), PMID 36648327
64. Johnson et al. (2024). *Sensitive remote homology search by local alignment of small positional embeddings from protein language models.* eLife. doi:[10.7554/eLife.91415](https://doi.org/10.7554/eLife.91415), PMID 38488154
65. Liu et al. (2024). *PLMSearch: Protein language model powers accurate and fast sequence search for remote homology.* Nature communications. doi:[10.1038/s41467-024-46808-5](https://doi.org/10.1038/s41467-024-46808-5), PMID 38555371
66. Hong et al. (2025). *Fast, sensitive detection of protein homologs using deep dense retrieval.* Nature biotechnology. doi:[10.1038/s41587-024-02353-6](https://doi.org/10.1038/s41587-024-02353-6), PMID 39123049

### Uncertainty ও calibration

67. Greenman et al. (2025). *Benchmarking uncertainty quantification for protein engineering.* PLoS computational biology. doi:[10.1371/journal.pcbi.1012639](https://doi.org/10.1371/journal.pcbi.1012639), PMID 39775201
68. Qayyum et al. (2026). *ImmUQBench: a benchmark on uncertainty quantification of protein immunogenicity prediction.* Oxford open immunology. doi:[10.1093/oxfimm/iqag003](https://doi.org/10.1093/oxfimm/iqag003), PMID 41859687

### Software ও method

69. Christiam et al. (2009). *BLAST+: architecture and applications.* BMC Bioinformatics. doi:[10.1186/1471-2105-10-421](https://doi.org/10.1186/1471-2105-10-421)
70. Eddy (2011). *Accelerated Profile HMM Searches.* PLoS Computational Biology. doi:[10.1371/journal.pcbi.1002195](https://doi.org/10.1371/journal.pcbi.1002195)
71. Fu et al. (2012). *CD-HIT: accelerated for clustering the next-generation sequencing data.* Bioinformatics. doi:[10.1093/bioinformatics/bts565](https://doi.org/10.1093/bioinformatics/bts565)
72. Steinegger et al. (2017). *MMseqs2 enables sensitive protein sequence searching for the analysis of massive data sets.* Nature Biotechnology. doi:[10.1038/nbt.3988](https://doi.org/10.1038/nbt.3988)
73. Kempen et al. (2023). *Fast and accurate protein structure search with Foldseek.* Nature Biotechnology. doi:[10.1038/s41587-023-01773-0](https://doi.org/10.1038/s41587-023-01773-0)
74. Notin et al. (2023). *ProteinGym: Large-Scale Benchmarks for Protein Design and Fitness Prediction.* bioRxiv (Cold Spring Harbor Laboratory). doi:[10.1101/2023.12.07.570727](https://doi.org/10.1101/2023.12.07.570727)

---

## ১৫. সংযুক্ত ফাইল

- [literature_corpus.csv](../literature/literature_corpus.csv) — ৭৪টি যাচাইকৃত reference, theme ও relevance note সহ
- [gap_verification.csv](../analysis/gap_verification.csv) — ৮টি research area-র gap status ও প্রমাণ
- [dataset_feasibility.csv](../analysis/dataset_feasibility.csv) — family-ভিত্তিক UniProt count, evidence level, query string
- [redundancy_report.csv](../analysis/redundancy_report.csv) — ৭টি identity threshold-এ cluster সংখ্যা
- [cross_family_identity.csv](../analysis/cross_family_identity.csv) — cross-family median best-hit identity matrix
- [model_comparison.csv](../analysis/model_comparison.csv) — ১১টি model/baseline-এর যাচাইকৃত config
- [direction_scoring.csv](../analysis/direction_scoring.csv) — ৬টি দিকের weighted scoring ও যুক্তি
- [pairwise_identity.py](../src/sequence_analysis/pairwise_identity.py) — §৫.২-এর identity matrix পুনরুৎপাদনের কোড
- [fig_family_availability.png](../figures/fig_family_availability.png) — চিত্র ১
- [fig_redundancy_identity.png](../figures/fig_redundancy_identity.png) — চিত্র ২
- [fig_pipeline.png](../figures/fig_pipeline.png) — চিত্র ৩
- [fig_roadmap.png](../figures/fig_roadmap.png) — চিত্র ৪

### Reproducibility নোট

- §৫-এর সব count UniProt REST ও InterPro API থেকে **২ ডিসেম্বর ২০২৬**-এ সংগৃহীত; query string `dataset_feasibility.csv`-তে।
- §৫.২-এর identity matrix `pairwise_identity.py` দিয়ে পুনরুৎপাদনযোগ্য (seed=0, Biopython `PairwiseAligner`, `scoring="blastp"`, local mode, identity = matches / min(len_i, len_j))।
- Model config HuggingFace `config.json` থেকে যাচাইকৃত; ESM-C-র public config ফাঁকা ছিল, তাই সেই ঘরগুলো অপূর্ণ রাখা হয়েছে।
- caspedia.org এই environment থেকে পৌঁছানো যায়নি; CasPEDIA সংক্রান্ত সব তথ্য প্রকাশিত paper-ভিত্তিক।

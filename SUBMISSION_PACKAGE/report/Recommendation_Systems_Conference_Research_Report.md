# Recommendation Systems: From Research Idea to Conference Publication

**A deep-research report and end-to-end execution playbook**

- **Prepared:** 18 November 2026
- **Working directory:** `C:\Users\vivek vibhuti\Downloads\recommendation`
- **Scope:** How to research, build, evaluate, and publish a recommender-system paper at a top venue (RecSys / SIGIR / KDD / WWW / CIKM / WSDM).
- **Note on dates:** Exact deadlines for 2027 venues are announced closer to the event. Everything marked *(est.)* below is an estimate from historical cycles and community calendars — always confirm on the official call-for-papers page before planning.

---

## Table of Contents

1. [Executive summary](#1-executive-summary)
2. [Why recommendation systems, and why now](#2-why-recommendation-systems-and-why-now)
3. [Where to publish: venue strategy](#3-where-to-publish-venue-strategy)
4. [The technical landscape: model taxonomy and evolution](#4-the-technical-landscape-model-taxonomy-and-evolution)
5. [The end-to-end execution flow](#5-the-end-to-end-execution-flow)
6. [Experimental protocol: what reviewers actually check](#6-experimental-protocol-what-reviewers-actually-check)
7. [Open problems and research-gap shortlist](#7-open-problems-and-research-gap-shortlist)
8. [How to write the paper](#8-how-to-write-the-paper)
9. [Submission mechanics and policy (RecSys template)](#9-submission-mechanics-and-policy-recsys-template)
10. [Datasets and benchmarks](#10-datasets-and-benchmarks)
11. [Libraries, frameworks, and infrastructure](#11-libraries-frameworks-and-infrastructure)
12. [Reference papers (annotated reading list)](#12-reference-papers-annotated-reading-list)
13. [Action plan: from today to submission](#13-action-plan-from-today-to-submission)
14. [Common reasons papers get rejected](#14-common-reasons-papers-get-rejected)
15. [Glossary](#15-glossary)
16. [Appendix A: BibTeX of key references](#appendix-a-bibtex-of-key-references)
17. [Appendix B: One-page checklist](#appendix-b-one-page-checklist)

---

## 1. Executive summary

A recommender-system paper is judged on **three things**: a clear, non-trivial *problem*; a *method* that plausibly solves it better than a strong baseline; and *evidence* (offline metrics, ablations, and ideally an online or user study) that the gain is real and not an artifact.

The field is in the middle of a **paradigm shift**. The classical pipeline — embedding tables + MLP ranking over implicit feedback (the "DLRM" paradigm) — is being challenged by:

- **Generative recommenders**: Meta's **HSTU** ("Actions Speak Louder than Words", ICML 2024) reformulates retrieval and ranking as sequential generative modeling and shows, for the first time, a **scaling law** in a deployed billion-user recommender.
- **Generative retrieval with semantic IDs**: **TIGER** (NeurIPS 2023) replaces item IDs with learned "semantic IDs" and autoregressively decodes the next item — unifying retrieval and ranking into one sequence-to-sequence model.
- **LLM-based recommendation**: a large body of 2023–2026 work uses LLMs as feature encoders, zero-shot rankers, reasoners, agents, and evaluators.
- **Diffusion-based recommendation**: a fast-growing 2024–2026 line using diffusion models for sequential recommendation, debiasing, and data augmentation.
- **Responsible recommendation**: fairness, popularity-bias mitigation, diversity, explainability, and conformal/risk-control methods (the RecSys 2025 best paper is in this area).

**Practical takeaway:** the easiest high-value entry point in 2026–2027 is a *well-scoped, rigorously evaluated* contribution on one of: (a) debiasing / risk control / conformal recommendation, (b) semantic-ID or generative retrieval at realistic scale, (c) LLM-as-ranker or LLM-as-simulator done with proper negative controls, or (d) reproducibility/benchmarking. All four are explicitly encouraged by the RecSys 2026 call.

**The single most important execution rule:** start from a *strong, current baseline* (SASRec, BERT4Rec, LightGCN, or a well-tuned two-tower) and a *fixed, publicly documented protocol* before you change anything. Most weak papers fail because the baseline was under-tuned or the protocol was not comparable.

---

## 2. Why recommendation systems, and why now

- Recommenders are among the highest-business-impact ML systems in existence (search, feeds, e-commerce, streaming, ads, jobs, health). This means abundant real problems and abundant data.
- The field has a **dedicated flagship conference (ACM RecSys, CORE rank A)** plus A* venues that regularly publish recommender work: SIGIR, KDD, WWW, and NeurIPS/ICML/AAAI/IJCAI.
- It is methodologically broad: collaborative filtering, representation learning, graph neural networks, sequence modeling, reinforcement learning, bandits, causal inference, information retrieval, human-computer interaction, and fairness — so many adjacent skills transfer.
- It is unusually **industry-friendly**: the RecSys Industry Track, the Reproducibility Track, and the new Research & Practice Notes track give multiple routes to publication.
- The current generative/LLM wave has created **many open, unclaimed questions** — a good time for a new researcher to enter.

---

## 3. Where to publish: venue strategy

### 3.1 Core venues (with 2027 outlook)

| Venue | CORE | Typical deadline | 2027 status | Acceptance (recent) | Best fit |
|---|---|---|---|---|---|
| **ACM RecSys** | A | Mid-April | 2027 in **Hawaiʻi, USA** (Sep–Oct, TBD); deadline ~Apr 2027 *(est.)* | 20–24% (full papers) | The dedicated home for RS research; all sub-areas |
| **SIGIR** | A* | Late Jan / early Feb | 2027 in **Silicon Valley, USA**; deadline ~14 Jan 2027 *(est.)* | ~20% | Ranking, retrieval, user behavior, neural IR |
| **KDD** | A* | Two cycles (~Feb & ~Jul) | 2027 in **San Jose, USA** (Aug); deadline ~Feb 2027 *(est.)* | ~20% | Large-scale, industrial, graph, causal, experimentation |
| **TheWebConf (WWW)** | A* | ~Sep–Oct prior year | 2027 in **Dublin, Ireland** (10–14 May); deadline ~Sep/Oct 2026 *(likely passed)* | ~20% | Web-scale, marketplaces, social/platform effects |
| **WSDM** | A | ~Aug prior year | 2027 in **Hong Kong** (15–19 Feb); short papers 16 Nov 2026 *(passed)* | ~20% | Search + data mining + RS, representation learning |
| **CIKM** | A | Mid–late May | 2027 in **Sydney, Australia** (25–29 Oct); deadline ~15 May 2027 *(est.)* | 26.9% (2026: 597/2216) | Knowledge graphs, heterogeneous data, IR+DB |
| **ECIR** | A | ~Sep–Oct prior year | 2027 in **Southampton, UK** (21–25 Mar); deadline ~Sep/Oct 2026 *(likely passed)* | ~25% | Personalized search, evaluation, user behavior |
| **CHI** | A* | ~Sep prior year | 2027 in **Pittsburgh, USA** (10–14 May); full papers ~Sep 2026, posters 20 Jan 2027 | ~25% | User studies, explanations, trust, interfaces |
| **UMAP** | A | ~Jan | 2027 deadline ~21 Jan 2027 *(est.)* | ~20% | User modeling, adaptation, personalization |
| **ICML / NeurIPS / AAAI / IJCAI** | A* | Jan / May / Aug / Jan | ICML ~22 Jan 2027, IJCAI ~25 Jan 2027, NeurIPS ~3 May 2027 *(all est.)* | ~25% | Methodologically novel ML contributions |
| **ECML-PKDD** | A | ~Mar | 2027 in **Eindhoven, NL** (20–24 Sep); deadline ~4 Mar 2027 *(est.)* | ~25% | ML methodology applied to RS |

**Journals (for extended versions):** ACM Transactions on Recommender Systems (**TORS**), ACM TOIS, ACM Computing Surveys (CSUR), IEEE TKDE, Frontiers of Computer Science, Information Fusion.

### 3.2 Recommended strategy

1. **Primary target:** ACM RecSys (long paper if the contribution is substantial; short paper if it is focused and complete). RecSys is the most forgiving venue for "RS-native" work and the most direct audience.
2. **Parallel considerations (not simultaneous submissions — dual submission is banned):**
   - If the contribution is more **ML-methodological** → SIGIR / KDD / ICML.
   - If it is more **human-centered / user study** → CHI / UMAP.
   - If you are **early-stage** → aim for a **workshop** at RecSys/SIGIR/KDD (much higher acceptance, great feedback), then extend to a full paper.
   - If you want a **low-risk first publication** → RecSys Research & Practice Notes (2 pages, later deadline) or a Reproducibility paper.
3. **Do not** submit the same work to two venues. Preprints (arXiv) are allowed at RecSys under a strict policy — read it before posting.

---

## 4. The technical landscape: model taxonomy and evolution

### 4.1 Milestone timeline

| Era | Milestone | Paper | Venue | Idea |
|---|---|---|---|---|
| 2008–09 | Implicit-feedback MF | Hu, Koren, Volinsky | ICDM 2008 | Confidence-weighted ALS for implicit data |
| 2009 | Matrix factorization | Koren, Bell, Volinsky | IEEE Computer 2009 | SVD++ / temporal dynamics; the Netflix-prize write-up |
| 2009 | Pairwise ranking | Rendle et al. (BPR) | UAI 2009 | Optimize AUC with pairwise logistic loss |
| 2015–16 | Session-based RNN | Hidasi et al. (GRU4Rec) | ICLR 2016 | Session recommendation with GRU + session-parallel mini-batches |
| 2017 | Neural CF | He et al. (NCF) | WWW 2017 | Replace inner product with an MLP over concatenated embeddings |
| 2018 | Self-attention sequence | Kang & McAuley (SASRec) | ICDM 2018 | Causal self-attention for next-item prediction |
| 2019 | Graph CF | Wang et al. (NGCF) | SIGIR 2019 | Embedding propagation on the user–item bipartite graph |
| 2019 | Bidirectional sequence | Sun et al. (BERT4Rec) | CIKM 2019 | Cloze-style masked item prediction |
| 2019 | Knowledge graph RS | Wang et al. (KGCN, KGAT) | WWW/KDD 2019 | Use KG neighborhoods / attention to enrich representations |
| 2020 | Simplified graph CF | He et al. (LightGCN) | SIGIR 2020 | Remove feature transformation & nonlinearities; linear neighborhood aggregation |
| 2020 | Unified library | Zhao et al. (RecBole) | CIKM 2020 | Reproducible, unified benchmarking |
| 2023 | Generative retrieval | Rajput et al. (TIGER) | NeurIPS 2023 | RQ-VAE semantic IDs + seq2seq next-item decoding |
| 2024 | Scaling laws / HSTU | Zhai et al. | ICML 2024 | Generative recommenders; trillion-parameter sequential transducers |
| 2024–26 | LLM4Rec, diffusion, conformal RS | many | many | See sections 4.5–4.8 |

### 4.2 Classical collaborative filtering (the mandatory baseline)

- **Matrix factorization (MF):** learn user vector `p_u` and item vector `q_i`; predict `r_ui = μ + b_u + b_i + p_uᵀ q_i`. Minimize regularized squared error on observed ratings. This is the *minimum* baseline.
- **Implicit feedback (Hu et al.):** treat all unobserved entries as negative with confidence `c_ui = 1 + α r_ui`; weighted-ALS. Essential if your data is clicks/views, not ratings.
- **BPR (Rendle et al.):** pairwise ranking loss `−ln σ(p_uᵀ q_i − p_uᵀ q_j)`; the standard objective for top-N recommendation with implicit feedback.
- **NCF (He et al.):** GMF (element-wise product) + MLP (concatenation) + fusion layer. Historically important, but note the **"NCF vs. MF revisited"** result: with proper tuning, plain MF is a very strong baseline and NCF's gains can vanish. **Always tune MF before claiming a neural win.**

### 4.3 Sequential / session-based recommendation

- **GRU4Rec** — GRU over the session; ranking loss (BPR / TOP1). Baseline for session data.
- **SASRec** — causal multi-head self-attention over the item sequence; faster and often better than RNNs; the *de facto* sequential baseline in 2024–2026 papers.
- **BERT4Rec** — bidirectional Transformer with masked-item prediction; stronger but not strictly causal (used for representation learning / data augmentation).
- **Variants worth knowing:** TiSASRec (time intervals), FMLP-Rec (Fourier-filter MLP), FEARec / BSARec (frequency-enhanced attention), CoSeRec / Contrastastive sequential models, and context-enhanced SASRec variants (e.g., CSASRec, 2026).
- **Evaluation subtlety:** sequential models are usually evaluated with **leave-one-out** (last item = ground truth) or **sliding window**, and with **sampled metrics** unless you rank the full catalog.

### 4.4 Graph-based recommendation

- **NGCF** — propagate embeddings over the user–item bipartite graph with learned transformations.
- **LightGCN** — the important simplification: keep only neighborhood aggregation (weighted sum), no feature transform, no nonlinearity. Usually the strongest *simple* graph baseline and the one to beat.
- **KGAT / KGCN** — incorporate a knowledge graph (item attributes, categories, brands) via graph convolution / attention. Good when you have side information.
- **Ultralight / sparseness concerns:** graph methods can be heavy; recent work questions their robustness and cost. A "does the KG really matter?" analysis is itself publishable.

### 4.5 LLM-based recommendation (the 2023–2026 wave)

A useful taxonomy:

1. **LLMs as feature encoders** — use LLM embeddings of item text/metadata as side features for a conventional model (e.g., TALLRec, CoLLM, LLMRG).
2. **LLMs as scorers / rankers** — zero-shot or prompted ranking (e.g., "LLMs are zero-shot rankers for recommender systems", Hou et al. 2023; pairwise ranking prompting, Qin et al. 2023).
3. **LLMs as reasoners / agents** — reasoning graphs, recommendation agents, conversational recommenders.
4. **LLMs as user simulators / evaluators** — LLM-as-a-judge, generative simulation of user behavior.
5. **Alignment / tuning** — TALLRec (lightweight tuning), LlamaRec, LLARA, P5 (pretrain-then-prompt), RecMind.
6. **RAG for recommendation** — retrieve item knowledge / reviews, then generate.

**Critical methodological caveat:** LLM-recsys papers are frequently rejected for **weak negative controls** (e.g., not comparing against a well-tuned SASRec/LightGCN, or not controlling for popularity). If you go this route, include (a) a strong classical baseline, (b) a "no-LLM" ablation, and (c) a popularity-bias check.

### 4.6 Generative retrieval and generative recommenders

- **TIGER (NeurIPS 2023):** learn a **Semantic ID** per item via RQ-VAE on item content embeddings; train a seq2seq model to autoregressively generate the next item's semantic ID. Unifies retrieval and ranking; improves cold-start generalization.
- **HSTU / "Actions Speak Louder than Words" (ICML 2024):** reformulate DLRMs as generative sequential transduction; introduce HSTU (a scalable sequential transducer) and M-FALCON inference; demonstrate **scaling laws** at billion-user scale. This is the single most influential industrial recsys paper of the last two years.
- **Why it matters for a paper:** generative retrieval is an *open* research direction — efficiency, semantic-ID quality, catalog updates, and cold-start are all unsolved.

### 4.7 Diffusion-based recommendation

- **Survey:** "Diffusion Models in Recommendation Systems: A Survey" (ACM TORS 2025; arXiv 2501.10548) gives a taxonomy along three axes (where diffusion is applied, what it generates, and how it is integrated).
- **Representative uses:** target-item generation (DiffRec, DimeRec, DiffDiv), data augmentation for sparse interactions, debiasing (InvDiff), cross-domain recommendation, and robustness.
- **Watch out:** diffusion inference is expensive; reviewers will ask about latency and whether gains justify cost. Frame efficiency honestly.

### 4.8 Responsible recommendation (explicitly encouraged by RecSys 2026)

- **Popularity bias:** recommenders over-recommend popular items; mitigations include inverse-propensity weighting, causal debiasing, and re-ranking.
- **Fairness:** user-side (consumer) and item-side (provider) fairness; multi-sided fairness.
- **Diversity / serendipity / novelty:** beyond-accuracy metrics; re-ranking objectives.
- **Explainability:** model-intrinsic (attention, KG paths) vs. model-agnostic (post-hoc).
- **Risk control:** the RecSys 2025 best paper, "You Don't Bring Me Flowers: Mitigating Unwanted Recommendations Through Conformal Risk Control" (De Toni et al.), is a strong signal that **conformal prediction / distribution-free risk control** is a hot, welcome topic.

### 4.9 Industrial architecture (the runtime flow)

The classic production cascade:

```
                       ┌─────────────────────────────┐
   user request ──────▶│  Candidate Generation        │  (millions → ~1,000s)
   + context           │  - two-tower ANN retrieval   │
                       │  - collaborative filtering   │
                       │  - graph / trending / rules  │
                       └──────────────┬──────────────┘
                                      ▼
                       ┌─────────────────────────────┐
                       │  Pre-ranking / Rough sort    │  (~1,000s → ~100s)
                       └──────────────┬──────────────┘
                                      ▼
                       ┌─────────────────────────────┐
                       │  Ranking (deep model)        │  (~100s → ~10s)
                       │  - DeepFM / DCN / DLRM / HSTU│
                       └──────────────┬──────────────┘
                                      ▼
                       ┌─────────────────────────────┐
                       │  Re-ranking & business rules  │  diversity, freshness,
                       │  - MMR / DPP / determinants  │  dedup, policy, ads
                       └──────────────┬──────────────┘
                                      ▼
                              Final recommendation list
```

- **Two-tower models** decouple query (user) and candidate (item) encoders so item embeddings can be precomputed and indexed with **ANN** (FAISS, ScaNN, HNSW). Standard for retrieval.
- **Ranking models** use rich cross-features and are too expensive to score the whole catalog.
- **Feature stores, online/offline consistency, and latency budgets** are the systems-side concerns that industry-track papers should address.

---

## 5. The end-to-end execution flow

This section has two parts: **(A) how the recommender system executes at runtime**, and **(B) how the research project executes** to produce a paper.

### 5.A Runtime flow of a recommender (what you are building)

See the cascade diagram in §4.9. At a minimum your project should implement:

1. **Feature/embedding layer** — user ID, item ID, categorical and numerical features, item text/image embeddings, context (time, device, location).
2. **Candidate generator** — for a small academic project, brute-force scoring of the full catalog is acceptable; for scale, implement a two-tower + ANN.
3. **Ranker** — a model that scores candidates with cross-features (DeepFM, DCN, DLRM, or a Transformer over the sequence).
4. **Re-ranker / policy layer** — diversity (MMR/DPP), freshness, dedup, business rules.
5. **Serving** — batch offline predictions for a benchmark, or an online service (FastAPI/gRPC + vector index) if you want a demo/system paper.

### 5.B Research project flow (the "whole flow" to a paper)

```
 Phase 0        Phase 1        Phase 2        Phase 3        Phase 4
 Scoping ───▶   Data &    ───▶  EDA &    ───▶  Baselines ───▶  Model
 & question      pipeline       protocol        reproduction    design
    │               │              │               │              │
    ▼               ▼              ▼               ▼              ▼
 Phase 5        Phase 6        Phase 7        Phase 8        Phase 9
 Training  ───▶  Offline   ───▶  Ablation ───▶  Online /  ───▶  Write &
 & tuning        evaluation     & analysis      user study     submit
```

#### Phase 0 — Scoping and question formulation (1–2 weeks)

- Write a **one-paragraph problem statement**: who the user is, what the decision is, what is suboptimal today, and what evidence would prove improvement.
- Convert it to a **testable hypothesis** with a metric: "Adding X will improve NDCG@10 by ≥ Y% over SASRec under leave-one-out on Z."
- Do a **related-work sweep** (20–40 papers) to confirm the gap is real. Use the reading list in §12.
- **Deliverable:** a 1-page research brief (problem, hypothesis, metric, datasets, baselines, risks).

#### Phase 1 — Data collection and pipeline (1–3 weeks)

- Choose dataset(s) from §10. Prefer standard benchmarks so reviewers can compare.
- Build a reproducible pipeline: download → parse → clean → filter (e.g., 5-core) → split → negative sampling → tensors.
- Record **provenance**: exact dataset version, filtering thresholds, random seeds, split files.
- **Deliverable:** a data-prep script + a `data_card.md` (statistics, license, splits, known biases).

#### Phase 2 — EDA and protocol definition (1 week)

- Report: #users, #items, #interactions, density, sparsity, rating distribution, long-tail/popularity distribution, temporal span.
- **Choose the evaluation protocol and freeze it:** split strategy, candidate set, K values, significance test.
- Write the protocol into a config file so every model uses the *same* split.
- **Deliverable:** `PROTOCOL.md` + config; a table of dataset statistics.

#### Phase 3 — Baseline reproduction (2–4 weeks) — *do not skip*

- Implement or pull in **at least 3 baselines** of increasing strength: e.g., Pop/U-Pop, MF/BPR, and one strong modern baseline (SASRec or LightGCN).
- Use a standard library (RecBole, or the authors' official code) to avoid implementation drift.
- **Tune each baseline properly** (hyperparameter search, early stopping, multiple seeds). A weak baseline is the #1 cause of rejectable "improvements".
- **Deliverable:** a results table where baselines match published numbers within a small tolerance.

#### Phase 4 — Model design (2–4 weeks)

- Design the smallest change that tests your hypothesis. Prefer a **principled modification** over a kitchen-sink architecture.
- State the **inductive bias** you are introducing and why it should help *this* problem.
- Implement with correct train/val/test separation and leak-free feature construction.
- **Deliverable:** model code + a clear "method" section draft with equations.

#### Phase 5 — Training and tuning (1–3 weeks)

- Use the same tuning budget for your model and baselines (or report both).
- Log everything (loss curves, validation metrics per epoch, hyperparameters, seeds, wall-clock).
- Use **early stopping** on a validation metric; report the best epoch.
- **Deliverable:** training logs, best checkpoints, a tuning spreadsheet.

#### Phase 6 — Offline evaluation (1–2 weeks)

- Report **multiple metrics** (see §6.2): at least one of Hit/Recall@K, NDCG@K, and one beyond-accuracy metric (diversity, coverage, or calibration).
- Report **variance** across seeds (mean ± std) and a **statistical test** (paired t-test or Wilcoxon signed-rank) against the strongest baseline.
- Report **efficiency**: parameters, training time, inference latency, memory.
- **Deliverable:** a main results table + a significance table.

#### Phase 7 — Ablation and analysis (1–2 weeks)

- **Ablate every component** you added. Show what happens if you remove each one.
- Do **diagnostic analyses**: performance vs. user activity level (cold vs. warm), vs. item popularity, vs. sequence length; attention/feature importance; error analysis.
- These analyses are often what separates a borderline paper from an accept.
- **Deliverable:** ablation table + 2–4 analysis figures.

#### Phase 8 — Online evaluation or user study (optional but powerful)

- **Online:** A/B test with real users; report CTR, conversion, dwell time, retention, and guardrail metrics. See §6.3.
- **User study:** if you claim a human-centered benefit (explanations, control, trust), run a study with ≥ 20–30 participants and pre-register hypotheses.
- If neither is possible (common in academic settings), say so honestly and strengthen the offline protocol instead.
- **Deliverable:** an online/user-study section with methodology and limitations.

#### Phase 9 — Writing and submission (3–6 weeks, overlapping)

- Draft in parallel with experiments (intro + related work first).
- Follow §8 for structure, §9 for submission mechanics.
- **Deliverable:** PDF, supplementary material, anonymous repo, rebuttal plan.

---

## 6. Experimental protocol: what reviewers actually check

### 6.1 Splitting and sampling (the most common source of invalid results)

| Protocol | When to use | Pitfall |
|---|---|---|
| **Random split** | Rating prediction, non-temporal | Leaks future into past; not realistic for sequential data |
| **Leave-one-out (LOO)** | Sequential / top-N | Standard for SASRec/BERT4Rec; must sample negatives consistently |
| **Temporal / sliding window** | Session and production-like settings | Must define train/val/test time cutoffs clearly |
| **Full-catalog ranking** | Small catalogs; gold-standard | Expensive but unbiased |
| **Sampled metrics** | Large catalogs | Biased; use **sampled-softmax correction** or **full ranking** on a fixed candidate set; always state the negative-sampling protocol |

**Hard rules:**
- Never tune on the test set.
- Use the same split for all models.
- If you use sampled negatives, use the *same* negatives for all models and report how they were sampled (uniform / popularity-based / in-batch).
- Report `K` explicitly (e.g., NDCG@10, HR@10).

### 6.2 Metrics

| Metric | Type | What it measures | When to report |
|---|---|---|---|
| **Hit Rate / Recall@K** | Rank-aware (binary) | Did we retrieve at least one relevant item / what fraction of relevant items appear | Default for top-N |
| **NDCG@K** | Rank-aware, graded | Ranking quality with position discount | Default; works with binary and graded relevance |
| **MRR** | Rank-aware | Rank of the first relevant item | "Next-item" / single-relevant settings |
| **MAP** | Rank-aware | Average precision across ranks | Multiple relevant items per user |
| **Precision@K** | Non-rank-aware | Fraction of top-K that is relevant | When the cost of false positives matters |
| **Coverage / Catalog coverage** | Beyond-accuracy | Fraction of items ever recommended | Diversity/fairness claims |
| **Intra-list diversity (ILD), DPP-based** | Beyond-accuracy | Dissimilarity within a list | Diversity claims |
| **Novelty / serendipity** | Beyond-accuracy | Unexpected but relevant items | Discovery claims |
| **Calibration / popularity bias** | Beyond-accuracy | Match between recommendation and item popularity distribution | Debiasing claims |
| **RMSE / MAE** | Predictive | Rating accuracy | Explicit-rating tasks only |

**Rule of thumb:** at least one retrieval/ranking metric **and** one beyond-accuracy metric. Accuracy-only papers are increasingly seen as incomplete.

### 6.3 Offline vs. online

- **Offline** = proxy metrics on historical data (NDCG, Recall, RMSE). Cheap, reproducible, but correlation with business impact can be weak.
- **Online** = live A/B test: CTR, conversion rate, dwell time, retention, revenue per user, plus guardrails (load time, diversity, fairness).
- Improve offline→online correlation by: aligning the offline objective with the online metric; using **session-level** and **per-user aggregated** metrics; and using counterfactual/offline-policy-evaluation estimators (IPS, DM, DR) when possible.
- If you cannot run an online test, say so and discuss the limitation explicitly — reviewers respect honesty.

### 6.4 Reproducibility package (reviewers are asked to assess this)

- Code with a fixed environment (`requirements.txt` / `environment.yml` / Docker).
- Exact split files (or a deterministic split script + seed).
- Hyperparameter configs and the tuning budget.
- Pre-trained checkpoints (optional but valued).
- A README with one-command reproduction.
- For RecSys reproducibility/resource tracks, artifacts **must** be available to reviewers and **must** be anonymized.

---

## 7. Open problems and research-gap shortlist

Use this as a menu. Pick **one** and go deep.

1. **Conformal / risk-controlled recommendation** — guarantee bounds on "unwanted" recommendations; the RecSys 2025 best paper shows the community wants this.
2. **Popularity-bias mitigation that doesn't hurt accuracy** — debiasing often trades off NDCG; find a method with a principled trade-off.
3. **Semantic-ID quality and catalog churn** — how to maintain semantic IDs as items are added/removed; incremental updates for TIGER-style models.
4. **Efficient generative retrieval** — reduce diffusion/generation latency to production budgets; speculative decoding for recommenders.
5. **LLM-as-ranker with strong negative controls** — a rigorous study comparing LLM ranking against tuned SASRec/LightGCN with proper popularity controls.
6. **Cold-start** — item cold start via content/semantic IDs; user cold start via preference elicitation or meta-learning.
7. **Evaluation methodology** — sampled-metric bias correction; offline metrics that actually predict online A/B outcomes; better sequential protocols.
8. **Beyond-accuracy optimization** — diversity/fairness/calibration as explicit objectives with Pareto analysis.
9. **Explainability that users trust** — causal or contrastive explanations; user studies measuring actual trust/control.
10. **Sequential recommendation with heterogeneous actions** — clicks, carts, purchases, dwell time, returns; multi-signal objectives.
11. **Multimodal recommendation** — vision-language item representations; when does modality actually help?
12. **Diffusion for debiasing / data augmentation** — rigorous comparisons against simpler augmentation.
13. **Cross-domain and multi-stakeholder recommendation** — joint objectives across stakeholders.
14. **Sustainable / eco-aware recommendation** — carbon-aware model selection and serving.
15. **Agentic recommenders** — LLM agents that plan and recommend; evaluation and safety.

---

## 8. How to write the paper

### 8.1 Standard structure (8-page long paper)

| Section | Approx. length | Purpose |
|---|---|---|
| Title + Abstract | 1 para | Hook + problem + method + headline result |
| 1. Introduction | 1 page | 5-point structure (see below) + contributions list |
| 2. Related Work | 0.5–1 page | Position your work; cite the right venues |
| 3. Problem Definition / Preliminaries | 0.5–1 page | Notation, task, data, metrics |
| 4. Method | 1.5–2 pages | Equations, architecture, why it should work |
| 5. Experiments | 2–3 pages | Setup, main table, ablations, analysis, limitations |
| 6. Discussion / Conclusion | 0.3–0.5 page | Implications, future work, no new claims |
| References | unlimited | ACM format; cite primary sources |

### 8.2 The five-point introduction (Stanford InfoLab template)

Answer these five questions, one paragraph each:

1. **What is the problem?**
2. **Why is it interesting and important?**
3. **Why is it hard?** (Why do naive approaches fail?)
4. **Why hasn't it been solved before?** (What's wrong with prior solutions, and how is yours different?)
5. **What are the key components of your approach and results?** Include limitations.

Then a **"Summary of Contributions"** bullet list, each item pointing to a section.

> The introduction is the most important part of the paper: reviewers often form an accept/reject inclination by the end of it and read the rest looking for evidence.

### 8.3 Abstract template

> *Recommender systems increasingly rely on X, but they suffer from Y, which causes Z. Existing approaches address Y by A or B, but they fail to C. In this paper, we propose D, which E. We evaluate on F datasets using G protocol, and show that D improves H by I% over strong baselines (including J), while K. We further analyze L and release code and data. These results imply M.*

- No citations in the abstract.
- State the **headline quantitative result** if you have one.
- Keep it self-contained (someone should understand it without reading the paper).

### 8.4 Figures and tables that reviewers remember

- **One teaser figure** that explains the problem and your idea in one glance.
- **One architecture/method figure** with clean notation.
- **One main results table** with bold best and underlined second-best, plus statistical significance markers.
- **One ablation table.**
- **One or two analysis plots** (e.g., performance vs. user activity / popularity; attention visualization).
- Caption every figure/table so it stands alone.

### 8.5 Related-work placement

- If you need a **strong defensive stance** early → Related Work as Section 2.
- If comparisons require your technical content → Related Work just before Conclusion.
- Cite **primary sources** and **recent (last 3 years) work**; include the canonical baselines (SASRec, BERT4Rec, LightGCN) and the venue-relevant papers.

---

## 9. Submission mechanics and policy (RecSys template)

The following reflects the **RecSys 2026** call (the most recent completed edition) — use it as the template, and re-check the 2027 CFP.

### 9.1 Key dates (RecSys 2026, for reference)

| Track | Abstract | Paper | Rebuttal | Notification | Camera-ready |
|---|---|---|---|---|---|
| Long / Short / Past-Present-Future | 14 Apr 2026 | 21 Apr 2026 | 4–9 Jun 2026 | 9 Jul 2026 | 27 Jul 2026 |
| Reproducibility / Resource | 28 Apr 2026 | 5 May 2026 | — | 9 Jul 2026 | 27 Jul 2026 |
| Industry | — | 21 May 2026 | — | 9 Jul 2026 | 27 Jul 2026 |
| Research & Practice Notes | — | 15 Jul 2026 | — | 10 Aug 2026 | 17 Aug 2026 |
| Doctoral Symposium | — | 9 Jun 2026 | — | 9 Jul 2026 | 27 Jul 2026 |

**RecSys 2026 acceptance rate for full papers: 20–24%.** Long papers: **8 content pages**; short/PPF: **4 content pages**; references do not count. **ACM 2-column `sigconf` format.**

### 9.2 Anonymity and formatting (hard requirements)

- **Double-blind.** No author names, affiliations, acknowledgments, or identifying information. Refer to your own prior work in the **third person**.
- Non-anonymized submissions are **desk-rejected without review**.
- Use the ACM `sigconf` template; page limits are strict; non-compliant submissions are desk-rejected.
- Provide an **anonymous repository** (e.g., [anonymous.4open.science](https://anonymous.4open.science/)) if you share code/data. Reviewers are not obligated to review auxiliary material, so the paper must be self-contained.
- Declare **conflicts of interest** with PC/SPC members before submitting; failure can desk-reject.

### 9.3 Preprints, AI use, ethics

- **Preprints** (arXiv) are allowed under a strict policy — read it; do not post in a way that breaks anonymity expectations.
- **Use of AI policy** exists — disclose any LLM assistance appropriately and do not use AI to fabricate results.
- **Human-subjects research** requires ethical review/IRB acknowledgment.
- **No dual submission** to any other venue or track.

### 9.4 Rebuttal

- RecSys allows a **short anonymous rebuttal** (in 2026: ~500 characters) whose sole purpose is to correct **factual errors or misconceptions**.
- Do **not** include new experiments, new material, or general responses — doing so disqualifies the rebuttal.
- Prepare your rebuttal by writing down, during review wait, any assumptions a reviewer might get wrong.

### 9.5 Useful official resources

- RecSys evaluation frameworks: `https://github.com/ACMRecSys/recsys-evaluation-frameworks`
- RecSys datasets: `https://github.com/ACMRecSys/recsys-datasets`
- ACM template: `https://www.acm.org/publications/proceedings-template`
- RecSys "checklist to strengthen a RecSys paper" (linked from the CFP)

---

## 10. Datasets and benchmarks

| Dataset | Domain | Scale | Feedback | Standard use |
|---|---|---|---|---|
| **MovieLens 100K/1M/20M/25M** | Movies | 100K–25M ratings | Explicit (0.5–5) | Rating prediction, general CF |
| **Amazon Reviews 2023** (McAuley Lab) | E-commerce (33 categories) | **571.54M reviews, 54.51M users, 48.19M items** | Explicit + text + metadata + timestamp | Modern benchmark; has **standard splits** |
| **Amazon product reviews (2018 version)** | E-commerce | 233M reviews | Explicit + text | Older standard (Beauty, Toys, Sports, etc.) |
| **Yelp Open Dataset** | Local businesses | ~8.6M reviews | Explicit + text + photos | POI/social recommendation |
| **Steam** | Games | ~4.5M reviews | Implicit + bundles | Session/sequential |
| **Goodreads** | Books | ~9.8M ratings + social | Explicit + social | Social/book recommendation |
| **LibraryThing / Epinions** | Books / general | ~1M / 181K ratings + social | Explicit + trust | Trust-aware / social RS |
| **MIND** | News | ~160K news, ~1M interactions | Implicit (clicks) | News recommendation |
| **Netflix Prize** | Movies | 100M ratings | Explicit | Historical MF benchmark |
| **Last.fm / Million Song Dataset** | Music | ~1B / 412K listening events | Implicit | Music/session |
| **Taobao / AliExpress / Tmall** | E-commerce | varies | Implicit | Industrial-scale |
| **RecSys Challenge datasets** | Varies yearly | Varies | Varies | Competition; reproducible |

**Selection advice:**
- For a **first paper**, use MovieLens-1M + one Amazon category (e.g., Beauty or Games) — small enough to iterate, standard enough to compare.
- For a **modern paper**, use Amazon Reviews 2023 (standard splits) or a well-known sequential benchmark set (Beauty, Games, ML-1M, Steam).
- Always report **5-core filtering** (or whatever you use) and the exact split.

---

## 11. Libraries, frameworks, and infrastructure

| Tool | Purpose | Why use it |
|---|---|---|
| **RecBole** (PyTorch) | 94+ algorithms, 44 datasets, unified protocol | Fast baseline reproduction; standard configs; RecBole 2.0 for newer models |
| **RecBole-GNN / RecBole-DA** | Graph / data-augmentation extensions | Graph baselines |
| **Elliot** | Reproducible RS evaluation | Strong protocol control |
| **Cornac** | Multimodal/VAE recommenders | Many baselines in one place |
| **PyTorch / TensorFlow Recommenders (TFRS)** | General modeling; two-tower retrieval | TFRS has official two-tower + ANN tutorials |
| **FAISS / ScaNN / HNSW (hnswlib)** | Approximate nearest-neighbor search | Candidate generation at scale |
| **Hugging Face `transformers` / `datasets`** | LLM/VLM encoders, dataset loading | LLM4Rec and multimodal work |
| **Weights & Biases / MLflow / TensorBoard** | Experiment tracking | Reproducibility |
| **DVC / Hydra / OmegaConf** | Data and config management | Clean pipelines |
| **Docker / conda** | Environment reproducibility | Required for artifact submissions |

**Recommended starter stack:** `RecBole` (baselines) + `PyTorch` (your model) + `Hydra` (configs) + `W&B` (tracking) + `FAISS` (if you do retrieval) + `Docker` (reproducibility).

---

## 12. Reference papers (annotated reading list)

Read in this order: **(A)** to understand the field, **(B)** to understand the current frontier, **(C)** to design your experiments.

### A. Foundations and surveys (read first)

1. **Koren, Bell, Volinsky (2009)** — *Matrix Factorization Techniques for Recommender Systems.* IEEE Computer. **The** MF reference; read for the rating-prediction framing.
2. **Hu, Koren, Volinsky (2008)** — *Collaborative Filtering for Implicit Feedback Datasets.* ICDM. The implicit-feedback objective; essential for click/view data.
3. **Rendle et al. (2009)** — *BPR: Bayesian Personalized Ranking from Implicit Feedback.* UAI. Pairwise ranking; the standard top-N loss.
4. **Zhang, Yao, Sun, Tay (2019)** — *Deep Learning based Recommender System: A Survey and New Perspectives.* ACM Computing Surveys 52(1). The canonical DL-recsys survey; taxonomy of model classes.
5. **Ricci, Rokach, Shapira (eds.)** — *Recommender Systems Handbook* (2nd ed., Springer). The field's reference book.
6. **Harper & Konstan (2016)** — *The MovieLens Datasets: History and Context.* ACM TiiS. Dataset provenance; cite when using MovieLens.
7. **Cremonesi, Koren, Turrin (2010)** — *Performance of recommender algorithms on top-N recommendation tasks.* RecSys. Classic top-N evaluation comparison.
8. **McAuley & Leskovec (2013)** — *Hidden Factors and Hidden Topics.* RecSys. Combining ratings with review text.

### B. Core modern models (your baselines)

9. **He et al. (2017)** — *Neural Collaborative Filtering.* WWW. NCF; read critically alongside the "NCF vs. MF revisited" paper.
10. **Kang & McAuley (2018)** — *Self-Attentive Sequential Recommendation (SASRec).* ICDM. **Your default sequential baseline.**
11. **Sun et al. (2019)** — *BERT4Rec.* CIKM. Bidirectional masked-item prediction.
12. **Hidasi et al. (2016)** — *Session-based Recommendations with Recurrent Neural Networks (GRU4Rec).* ICLR. Session baseline.
13. **Wang et al. (2019)** — *Neural Graph Collaborative Filtering (NGCF).* SIGIR. Graph CF with transformations.
14. **He et al. (2020)** — *LightGCN.* SIGIR. **Your default graph baseline** (simple, strong).
15. **Wang et al. (2019)** — *KGAT.* KDD; and **Wang et al. (2019)** — *KGCN.* WWW. Knowledge-graph-enhanced RS.
16. **Zhai et al. (2024)** — *Actions Speak Louder than Words: Trillion-Parameter Sequential Transducers for Generative Recommendations (HSTU).* ICML. The generative-recommender / scaling-law paper.
17. **Rajput et al. (2023)** — *Recommender Systems with Generative Retrieval (TIGER).* NeurIPS. Semantic IDs + generative retrieval.

### C. LLM, diffusion, multimodal, responsible RS (frontier)

18. **Lin et al. (2024/2025)** — *How Can Recommender Systems Benefit from Large Language Models: A Survey.* LLM4Rec taxonomy.
19. **Zhao et al. (2024)** — *Recommender Systems in the Era of Large Language Models (LLMs).* Another LLM4Rec survey.
20. **Hou et al. (2023)** — *Large Language Models are Zero-shot Rankers for Recommender Systems.*
21. **Bao et al. (2023)** — *TALLRec: An Effective and Efficient Tuning Framework to Align LLM with Recommendation.*
22. **Guan et al. (2025)** — *Large Language Models for Recommender Systems: A Problem-Oriented Roadmap.* (TST) — good framing of open problems.
23. **Deldjoo et al. (2024)** — *A Review of Modern Recommender Systems Using Generative Models.* KDD. Gen-RecSys survey.
24. **Diffusion Models in Recommendation Systems: A Survey** (ACM TORS 2025; arXiv 2501.10548). Diffusion taxonomy.
25. **Liu et al. (2025)** — *Multimodal Recommender Systems: A Survey.* ACM TORS.
26. **Zhao et al. (2024)** — *Fairness and Diversity in Recommender Systems: A Survey.* ACM TORS.
27. **Wang et al. (2022)** — *A Survey on the Fairness of Recommender Systems.* Bias vs. fairness distinction.
28. **Chen et al. (2023)** — *Bias and Debias in Recommender System: A Survey and Future Directions.*
29. **Pan et al. (2025)** — *A survey on sequential recommendation.* Frontiers of Computer Science. Recent SR taxonomy.
30. **De Toni et al. (2025)** — *You Don't Bring Me Flowers: Mitigating Unwanted Recommendations Through Conformal Risk Control.* **RecSys 2025 Best Full Paper.** Shows the community's current priorities.
31. **Zhao et al. (2020)** — *RecBole: Towards a Unified, Comprehensive and Efficient Framework for Recommendation Algorithms.* CIKM. Use it for experiments.
32. **Hou et al. (2024)** — *Bridging Language and Items for Retrieval and Recommendation* (Amazon Reviews 2023). Dataset + benchmark.

### D. Evaluation and methodology (read before you run experiments)

33. **Cremonesi et al. (2010)** — top-N evaluation (see #7).
34. **Dacrema, Cremonesi, Jannach (2021)** — *Are We Really Making Much Progress?* (revisited critiques of NCF-era results) — a cautionary methodology paper.
35. **Anelli et al. (2021+)** — top-N metrics and sampled-metric bias work (RecBole group).
36. **"Offline A/B testing for Recommender Systems"** (arXiv 1801.07030) — offline estimators vs. online business metrics.
37. **A/B testing methodology** — Kohavi et al., *Trustworthy Online Controlled Experiments* (book) — the standard reference for online evaluation.

### E. Industrial / systems

38. **Two-tower / deep retrieval** — Google Cloud "Scaling deep retrieval with TensorFlow Recommenders and Vertex AI Matching Engine" (architecture reference).
39. **Covington, Adams, Sargin (2016)** — *Deep Neural Networks for YouTube Recommendations.* RecSys. The classic candidate-generation + ranking cascade.
40. **Meta's generative-recommenders repository** — `https://github.com/meta-recsys/generative-recommenders` (HSTU code + configs).

---

## 13. Action plan: from today to submission

**Today is 18 Nov 2026.** The next realistic main-track target is **RecSys 2027 (~Apr 2027, est.)**, with **CIKM 2027 (~May 2027, est.)** as a strong fallback. Work backward from the deadline.

### Track A — aggressive (RecSys 2027 main track, ~Apr 2027)

| Weeks | Dates (2026–27) | Focus | Deliverable |
|---|---|---|---|
| 1–2 | 18 Nov – 1 Dec | Scoping + 30-paper related-work sweep | 1-page research brief; gap statement |
| 2–4 | 1 – 22 Dec | Data pipeline + EDA + frozen protocol | `data_card.md`, `PROTOCOL.md`, configs |
| 4–7 | 22 Dec – 12 Jan | Baseline reproduction (Pop, MF/BPR, SASRec or LightGCN) | Baseline table matching published numbers |
| 6–10 | 1 Jan – 15 Feb | Model design + implementation + tuning | Working model; training logs |
| 10–13 | 15 Feb – 8 Mar | Offline eval + ablations + analysis | Main table, ablation table, 3–4 figures |
| 12–15 | 1 – 29 Mar | Draft writing (intro/method/experiments) | Full draft |
| 15–17 | 29 Mar – 19 Apr | Internal review, formatting, anonymization, submission | Submission package |
| — | ~Apr 2027 | **Submit** (abstract + paper) | — |
| +6–8 wks | Jun 2027 | Rebuttal | Rebuttal note |
| — | Jul 2027 | Notification; camera-ready | Final version |

### Track B — safer (workshop or short paper first)

- Target a **RecSys/SIGIR/KDD 2027 workshop** (deadlines typically spring–summer; acceptance much higher). Get feedback, then extend to a full paper.
- Or target **RecSys Research & Practice Notes** (short, later deadline) for early-stage work.

### Continuous habits (every week)

- Keep a **research log** (what you ran, what worked, what failed).
- Commit code + configs daily; tag experiments.
- Re-read your problem statement weekly to avoid scope creep.

---

## 14. Common reasons papers get rejected

1. **Weak/under-tuned baselines.** "Our method beats Pop and an untuned MF" is not acceptable.
2. **No clear problem or contribution.** "We add a module to X" without a hypothesis.
3. **Evaluation flaws.** Random split on temporal data; sampled metrics with no correction; tuning on test; no significance test; no variance.
4. **Overclaimed results.** Accuracy gain with no beyond-accuracy analysis; no limitations.
5. **Missing related work.** Failing to cite SASRec/BERT4Rec/LightGCN/LLM4Rec or recent papers.
6. **Not reproducible.** No code/config/split; vague hyperparameters.
7. **Formatting/anonymity violations.** Desk rejection (no review).
8. **Dual submission / preprint policy violation.**
9. **LLM papers with no negative controls.** Not comparing against a tuned classical baseline; ignoring popularity bias.
10. **Novelty without rigor, or rigor without novelty.** Both are needed.

---

## 15. Glossary

| Term | Meaning |
|---|---|
| **CF** | Collaborative filtering — infer preferences from collective behavior |
| **MF** | Matrix factorization — learn latent user/item vectors |
| **Implicit feedback** | Clicks/views/purchases (no explicit ratings); unobserved ≠ disliked |
| **LOO** | Leave-one-out evaluation (last item held out as ground truth) |
| **HR@K / Recall@K** | Hit rate / recall at cutoff K |
| **NDCG@K** | Normalized discounted cumulative gain at K |
| **MRR / MAP** | Mean reciprocal rank / mean average precision |
| **ANN** | Approximate nearest neighbor (FAISS/ScaNN/HNSW) |
| **Two-tower** | Separate user and item encoders for fast retrieval |
| **DLRM** | Deep Learning Recommendation Model (embedding tables + MLP) |
| **Semantic ID** | Learned discrete code representing an item's content (TIGER) |
| **HSTU** | Meta's generative sequential transducer |
| **BPR** | Bayesian personalized ranking (pairwise loss) |
| **SASRec / BERT4Rec** | Self-attentive / bidirectional sequential recommenders |
| **LightGCN / NGCF** | Graph convolutional recommenders |
| **KGAT / KGCN** | Knowledge-graph-aware recommenders |
| **Popularity bias** | Over-recommendation of already-popular items |
| **Calibration** | Matching recommendation distribution to user interest distribution |
| **Conformal risk control** | Distribution-free guarantees on undesired outcomes |
| **A/B test** | Randomized online controlled experiment |
| **Guardrail metric** | Metric that must not degrade (latency, fairness, diversity) |

---

## Appendix A: BibTeX of key references

```bibtex
@article{koren2009matrix,
  title={Matrix factorization techniques for recommender systems},
  author={Koren, Yehuda and Bell, Robert and Volinsky, Chris},
  journal={Computer}, volume={42}, number={8}, pages={30--37}, year={2009}, publisher={IEEE}
}

@inproceedings{hu2008collaborative,
  title={Collaborative filtering for implicit feedback datasets},
  author={Hu, Yifan and Koren, Yehuda and Volinsky, Chris},
  booktitle={ICDM}, pages={263--272}, year={2008}
}

@inproceedings{rendle2009bpr,
  title={{BPR}: Bayesian personalized ranking from implicit feedback},
  author={Rendle, Steffen and Freudenthaler, Christoph and Gantner, Zeno and Schmidt-Thieme, Lars},
  booktitle={UAI}, pages={452--461}, year={2009}
}

@article{zhang2019deep,
  title={Deep learning based recommender system: A survey and new perspectives},
  author={Zhang, Shuai and Yao, Lina and Sun, Aixin and Tay, Yi},
  journal={ACM Computing Surveys}, volume={52}, number={1}, pages={1--38}, year={2019}
}

@inproceedings{he2017neural,
  title={Neural collaborative filtering},
  author={He, Xiangnan and Liao, Lizi and Zhang, Hanwang and Nie, Liqiang and Hu, Xia and Chua, Tat-Seng},
  booktitle={WWW}, pages={173--182}, year={2017}
}

@inproceedings{kang2018self,
  title={Self-attentive sequential recommendation},
  author={Kang, Wang-Cheng and McAuley, Julian},
  booktitle={ICDM}, pages={97--106}, year={2018}
}

@inproceedings{sun2019bert4rec,
  title={{BERT4Rec}: Sequential recommendation with bidirectional encoder representations from transformer},
  author={Sun, Fei and Liu, Jun and Wu, Jian and Pei, Changhua and Lin, Xiao and Ou, Wenwu and Jiang, Peng},
  booktitle={CIKM}, pages={1441--1450}, year={2019}
}

@inproceedings{hidasi2016session,
  title={Session-based recommendations with recurrent neural networks},
  author={Hidasi, Bal{\'a}zs and Karatzoglou, Alexandros and Baltrunas, Linas and Tikk, Domonkos},
  booktitle={ICLR}, year={2016}
}

@inproceedings{wang2019neural,
  title={Neural graph collaborative filtering},
  author={Wang, Xiang and He, Xiangnan and Wang, Meng and Feng, Fuli and Chua, Tat-Seng},
  booktitle={SIGIR}, pages={165--174}, year={2019}
}

@inproceedings{he2020lightgcn,
  title={{LightGCN}: Simplifying and powering graph convolution network for recommendation},
  author={He, Xiangnan and Deng, Kuan and Wang, Xiang and Li, Yan and Zhang, Yong-Dong and Wang, Meng},
  booktitle={SIGIR}, pages={639--648}, year={2020}
}

@inproceedings{wang2019kgat,
  title={{KGAT}: Knowledge graph attention network for recommendation},
  author={Wang, Xiang and He, Xiangnan and Cao, Yixin and Liu, Meng and Chua, Tat-Seng},
  booktitle={KDD}, pages={950--958}, year={2019}
}

@inproceedings{wang2019kgcn,
  title={Knowledge graph convolutional networks for recommender systems},
  author={Wang, Hongwei and Zhao, Miao and Xie, Xie and Li, Wenjie and Guo, Minyi},
  booktitle={WWW}, pages={3307--3313}, year={2019}
}

@inproceedings{rajput2023recommender,
  title={Recommender systems with generative retrieval},
  author={Rajput, Shashank and Mehta, Nikhil and Singh, Anima and Keshavan, Raghunandan H and Vu, Trung and Heldt, Lukasz and Hong, Lichan and Tay, Yi and Tran, Vinh Q and Samost, Jonah and others},
  booktitle={NeurIPS}, pages={33415--33437}, year={2023}
}

@inproceedings{zhai2024actions,
  title={Actions speak louder than words: Trillion-parameter sequential transducers for generative recommendations},
  author={Zhai, Jiaqi and Liao, Lucy and others},
  booktitle={ICML}, year={2024}
}

@article{lin2024how,
  title={How can recommender systems benefit from large language models: A survey},
  author={Lin, Jianghao and Dai, Xinyi and others},
  journal={Frontiers of Computer Science}, year={2025}
}

@article{zhao2024recommender,
  title={Recommender systems in the era of large language models ({LLMs})},
  author={Zhao, Zihan and Fan, others},
  journal={arXiv preprint arXiv:2407.07487}, year={2024}
}

@inproceedings{hou2023large,
  title={Large language models are zero-shot rankers for recommender systems},
  author={Hou, Yupeng and Zhang, Jun and others},
  booktitle={ECIR}, year={2024}
}

@article{deldjoo2024review,
  title={A review of modern recommender systems using generative models},
  author={Deldjoo, Yashar and others},
  journal={KDD}, year={2024}
}

@article{diffusion2025survey,
  title={Diffusion models in recommendation systems: A survey},
  author={Anonymous},
  journal={ACM TORS}, year={2025}
}

@article{liu2025multimodal,
  title={Multimodal recommender systems: A survey},
  author={Liu, Qidong and others},
  journal={ACM TORS}, year={2025}
}

@article{zhao2024fairness,
  title={Fairness and diversity in recommender systems: A survey},
  author={Zhao, Yuying and others},
  journal={ACM TORS}, year={2024}
}

@article{pan2025survey,
  title={A survey on sequential recommendation},
  author={Pan, Liwei and others},
  journal={Frontiers of Computer Science}, year={2025}
}

@inproceedings{zhao2020recbole,
  title={{RecBole}: Towards a unified, comprehensive and efficient framework for recommendation algorithms},
  author={Zhao, Wayne Xin and others},
  booktitle={CIKM}, pages={4653--4664}, year={2020}
}

@inproceedings{cremonesi2010performance,
  title={Performance of recommender algorithms on top-{N} recommendation tasks},
  author={Cremonesi, Paolo and Koren, Yehuda and Turrin, Roberto},
  booktitle={RecSys}, pages={39--46}, year={2010}
}

@article{hou2024bridging,
  title={Bridging language and items for retrieval and recommendation},
  author={Hou, Yupeng and Li, Jiacheng and He, Zhankui and Yan, An and Chen, Xiusi and McAuley, Julian},
  journal={arXiv preprint arXiv:2403.03952}, year={2024}
}

@inproceedings{detoni2025you,
  title={You don't bring me flowers: Mitigating unwanted recommendations through conformal risk control},
  author={De Toni, Giovanni and others},
  booktitle={RecSys}, year={2025}
}
```

> Add the remaining papers (YouTube DNN, TALLRec, offline A/B testing, fairness surveys, etc.) in the same style as you read them; keep one `.bib` file per project.

---

## Appendix B: One-page checklist

**Before you start**
- [ ] One-paragraph problem statement and testable hypothesis written.
- [ ] 20–40 related papers read; gap confirmed.
- [ ] Dataset(s) chosen; license and split policy checked.
- [ ] Protocol frozen (split, K, negative sampling, seeds, significance test).
- [ ] Evaluation framework chosen (RecBole recommended).

**Experiments**
- [ ] At least 3 baselines, including one strong modern baseline (SASRec or LightGCN).
- [ ] Baselines tuned with the same budget as your model.
- [ ] Baselines reproduce published numbers within tolerance.
- [ ] Main table: multiple metrics, mean ± std, significance markers.
- [ ] Ablation table: every added component removed.
- [ ] At least one beyond-accuracy metric (diversity/coverage/calibration).
- [ ] Efficiency reported (params, train time, inference latency).
- [ ] Limitations section written.

**Writing**
- [ ] Five-point introduction + contributions list.
- [ ] Self-contained abstract with headline result.
- [ ] One teaser figure, one method figure, one main table, one ablation table.
- [ ] Related work covers canonical + recent papers.
- [ ] Limitations and future work stated.

**Submission**
- [ ] Official template and page limit respected.
- [ ] Fully anonymized (no names, affiliations, acknowledgments, self-identifying links).
- [ ] Conflicts of interest declared.
- [ ] Anonymous repo (if shared) verified anonymous.
- [ ] Preprint policy checked before posting to arXiv.
- [ ] Rebuttal plan prepared (facts/misconceptions only, within character limit).

---

*End of report. Last verified against official RecSys 2026 CFP and community conference calendars as of 18 November 2026. Always confirm 2027 deadlines on the official conference pages.*

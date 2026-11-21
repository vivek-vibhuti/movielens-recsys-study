# Unified results — frozen temporal leave-one-out protocol

All numbers: test split, k=10, ratings ≥ 4, full ranking, seen items masked.

## Table 1. Accuracy

| Dataset | Model | HR@10 | NDCG@10 | MRR@10 |
|---|---|---:|---:|---:|
| ML-100K | SASRec (default run) | 0.1285 | 0.0619 | 0.0418 |
| ML-100K | SASRec (tuned) | 0.1338 | 0.0578 | 0.0351 |
| ML-100K | BERT4Rec (default run) | 0.1200 | 0.0555 | 0.0364 |
| ML-100K | BERT4Rec (tuned) | 0.1168 | 0.0545 | 0.0361 |
| ML-100K | ALS(a=10.0,r=0.1) | 0.0998 | 0.0504 | 0.0356 |
| ML-100K | LightGCN (tuned) | 0.0998 | 0.0486 | 0.0334 |
| ML-100K | UserKNN(k=20) | 0.0945 | 0.0427 | 0.0272 |
| ML-100K | Hybrid(a=0.25) | 0.0892 | 0.0410 | 0.0265 |
| ML-100K | SVD(k=32) | 0.0892 | 0.0404 | 0.0257 |
| ML-100K | ItemKNN(k=200) | 0.0743 | 0.0359 | 0.0243 |
| ML-100K | Popularity | 0.0584 | 0.0282 | 0.0192 |
| ML-1M | ALS(a=10.0,r=0.1) | 0.0764 | 0.0378 | 0.0263 |
| ML-1M | ItemKNN(k=20) | 0.0532 | 0.0265 | 0.0186 |
| ML-1M | Popularity | 0.0388 | 0.0190 | 0.0132 |

## Table 2. Beyond accuracy

| Dataset | Model | Coverage@10 | AvgPop@10 | Tail%@10 |
|---|---|---:|---:|---:|
| ML-100K | SASRec (default run) | 0.3446 | 149.88 | 0.0006 |
| ML-100K | SASRec (tuned) | 0.4814 | 135.64 | 0.0015 |
| ML-100K | BERT4Rec (default run) | 0.5470 | 130.78 | 0.0064 |
| ML-100K | BERT4Rec (tuned) | 0.3833 | 151.00 | 0.0030 |
| ML-100K | ALS(a=10.0,r=0.1) | 0.4112 | 147.28 | 0.0000 |
| ML-100K | LightGCN (tuned) | 0.0767 | 291.65 | 0.0010 |
| ML-100K | UserKNN(k=20) | 0.2122 | 211.54 | 0.0000 |
| ML-100K | Hybrid(a=0.25) | 0.2232 | 188.24 | 0.0000 |
| ML-100K | SVD(k=32) | 0.2764 | 174.40 | 0.0000 |
| ML-100K | ItemKNN(k=200) | 0.0968 | 262.72 | 0.0000 |
| ML-100K | Popularity | 0.0442 | 311.99 | 0.0000 |
| ML-1M | ALS(a=10.0,r=0.1) | 0.3733 | 996.13 | 0.0000 |
| ML-1M | ItemKNN(k=20) | 0.1081 | 1743.38 | 0.0000 |
| ML-1M | Popularity | 0.0326 | 2118.56 | 0.0000 |

## Table 3. Deep models across 3 seeds (mean ± std, validation-selected config)

| Model | HR@10 | NDCG@10 | MRR@10 | Coverage@10 | AvgPop@10 | Tail%@10 |
|---|---:|---:|---:|---:|---:|---:|
| BERT4Rec | 0.1139 ± 0.0033 | 0.0557 ± 0.0008 | 0.0382 ± 0.0016 | 0.3748 ± 0.0553 | 146.33 ± 5.42 | 0.0043 ± 0.0016 |
| LightGCN | 0.1001 ± 0.0039 | 0.0491 ± 0.0029 | 0.0339 ± 0.0026 | 0.0840 ± 0.0072 | 285.37 ± 12.47 | 0.0009 ± 0.0003 |
| SASRec | 0.1316 ± 0.0038 | 0.0579 ± 0.0009 | 0.0358 ± 0.0005 | 0.5412 ± 0.0670 | 129.60 ± 4.84 | 0.0046 ± 0.0033 |

## Table 4. Paired bootstrap: deep models vs each other (3-seed per-user metrics, 10,000 resamples)

| Comparison | ΔNDCG@10 | p (NDCG) | ΔHR@10 | p (HR) | Significant at 0.05? |
|---|---:|---:|---:|---:|---|
| SASRec vs BERT4Rec | +0.0022 | 0.5942 | +0.0177 | 0.0320 | yes |
| SASRec vs LightGCN | +0.0088 | 0.1686 | +0.0315 | 0.0066 | yes |
| BERT4Rec vs LightGCN | +0.0066 | 0.3028 | +0.0138 | 0.2264 | no |

## Table 5. Rating prediction — MAE / RMSE (secondary explicit-feedback track, all ratings 1–5)

Separate track, NOT comparable with the ranking tables above:
all ratings retained, same per-user temporal split, MAE/RMSE on test.

| Dataset | Model | MAE | RMSE | Selected configuration |
|---|---|---:|---:|---|
| ML-100k | GlobalMean | 1.0311 | 1.2300 | — |
| ML-100k | UserMean | 0.9421 | 1.1915 | — |
| ML-100k | ItemMean | 0.9042 | 1.1279 | — |
| ML-100k | BiasedBaseline | 0.8688 | 1.1053 | — |
| ML-100k | BiasedMF | 0.8194 | 1.0387 | rank=16, reg=0.1, epochs_best=37 |
| ML-1m | GlobalMean | 0.9816 | 1.1682 | — |
| ML-1m | UserMean | 0.8865 | 1.1116 | — |
| ML-1m | ItemMean | 0.8219 | 1.0232 | — |
| ML-1m | BiasedBaseline | 0.7814 | 0.9960 | — |
| ML-1m | BiasedMF | 0.7172 | 0.9051 | rank=32, reg=0.05, epochs_best=29 |

## Table 6. Hyper-parameter search (selection on validation only)

| Dataset | Model | Selected config | Best valid NDCG@10 | Test NDCG@10 | Epochs | Train (s) |
|---|---|---|---:|---:|---:|---:|
| ML-100K | BERT4Rec | `learning_rate=0.001, hidden_dropout_prob=0.3, attn_dropout_prob=0.3` | 0.0626 | 0.0545 | 30 | 556 |
| ML-100K | LightGCN | `learning_rate=0.001, reg_weight=1e-05` | 0.0440 | 0.0486 | 20 | 97 |
| ML-100K | SASRec | `learning_rate=0.001, hidden_dropout_prob=0.3, attn_dropout_prob=0.3` | 0.0594 | 0.0578 | 22 | 559 |

## Table 7. CDR debiasing (do-no-harm λ: NDCG loss ≤ 1%)

| Dataset | Base model | Operator | λ | HR@10 | NDCG@10 | Coverage@10 | AvgPop@10 | Tail%@10 | ΔNDCG | p(NDCG) |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| ML-100K | BERT4Rec | cdr | 0.1 | 0.1146 | 0.0549 | 0.5345 | 112.04 | 0.0180 | +0.0003 | 0.898 |
| ML-100K | BERT4Rec | addpen | 0.2 | 0.1178 | 0.0549 | 0.4772 | 130.55 | 0.0104 | +0.0003 | 0.844 |
| ML-100K | BERT4Rec | expo | 0.1 | 0.1146 | 0.0549 | 0.5345 | 112.04 | 0.0180 | +0.0003 | 0.898 |
| ML-100K | LightGCN | cdr | 0.3 | 0.0987 | 0.0491 | 0.1050 | 253.04 | 0.0104 | +0.0005 | 0.916 |
| ML-100K | LightGCN | addpen | 0.05 | 0.0998 | 0.0489 | 0.0718 | 288.12 | 0.0183 | +0.0003 | 0.018 |
| ML-100K | LightGCN | expo | 0.3 | 0.0987 | 0.0491 | 0.1050 | 253.04 | 0.0104 | +0.0005 | 0.916 |
| ML-100K | SASRec | cdr | 0.02 | 0.1327 | 0.0582 | 0.5048 | 130.18 | 0.0019 | +0.0004 | 0.764 |
| ML-100K | SASRec | addpen | 0.15 | 0.1306 | 0.0580 | 0.5249 | 124.47 | 0.0029 | +0.0002 | 0.960 |
| ML-100K | SASRec | expo | 0.02 | 0.1327 | 0.0582 | 0.5048 | 130.18 | 0.0019 | +0.0004 | 0.764 |

## Table 8. λ sweep (accuracy ↔ bias frontier)

**ML-100K / BERT4Rec — cdr sweep** (λ=0 is the unmodified model)

| λ | HR@10 | NDCG@10 | Coverage@10 | AvgPop@10 | Tail%@10 |
|---:|---:|---:|---:|---:|---:|
| 0 (base) | 0.1168 | 0.0545 | 0.3833 | 151.00 | 0.0028 |
| 0.02 | 0.1168 | 0.0550 | 0.4151 | 143.24 | 0.0042 |
| 0.05 | 0.1189 | 0.0564 | 0.4593 | 132.12 | 0.0073 |
| 0.1 **←** | 0.1146 | 0.0549 | 0.5345 | 112.04 | 0.0180 |
| 0.15 | 0.1083 | 0.0499 | 0.6001 | 92.73 | 0.0344 |
| 0.2 | 0.0881 | 0.0394 | 0.6706 | 73.75 | 0.0545 |
| 0.3 | 0.0552 | 0.0227 | 0.7300 | 46.22 | 0.1056 |
| 0.5 | 0.0191 | 0.0076 | 0.7065 | 21.18 | 0.2012 |
| 0.7 | 0.0149 | 0.0058 | 0.6499 | 13.27 | 0.2731 |
| 1 | 0.0085 | 0.0030 | 0.5677 | 9.17 | 0.3419 |

**ML-100K / LightGCN — cdr sweep** (λ=0 is the unmodified model)

| λ | HR@10 | NDCG@10 | Coverage@10 | AvgPop@10 | Tail%@10 |
|---:|---:|---:|---:|---:|---:|
| 0 (base) | 0.0998 | 0.0486 | 0.0767 | 291.65 | 0.0008 |
| 0.02 | 0.1008 | 0.0492 | 0.0787 | 290.55 | 0.0014 |
| 0.05 | 0.1008 | 0.0494 | 0.0780 | 289.00 | 0.0033 |
| 0.1 | 0.1019 | 0.0493 | 0.0780 | 285.35 | 0.0076 |
| 0.15 | 0.1040 | 0.0498 | 0.0870 | 280.02 | 0.0093 |
| 0.2 | 0.1019 | 0.0493 | 0.0877 | 274.27 | 0.0101 |
| 0.3 **←** | 0.0987 | 0.0491 | 0.1050 | 253.04 | 0.0104 |
| 0.5 | 0.0244 | 0.0115 | 0.0981 | 47.99 | 0.0111 |
| 0.7 | 0.0138 | 0.0070 | 0.0808 | 17.24 | 0.0125 |
| 1 | 0.0032 | 0.0010 | 0.0773 | 9.45 | 0.0169 |

**ML-100K / SASRec — cdr sweep** (λ=0 is the unmodified model)

| λ | HR@10 | NDCG@10 | Coverage@10 | AvgPop@10 | Tail%@10 |
|---:|---:|---:|---:|---:|---:|
| 0 (base) | 0.1338 | 0.0578 | 0.4814 | 135.64 | 0.0013 |
| 0.02 **←** | 0.1327 | 0.0582 | 0.5048 | 130.18 | 0.0019 |
| 0.05 | 0.1274 | 0.0567 | 0.5331 | 120.58 | 0.0028 |
| 0.1 | 0.1263 | 0.0539 | 0.5884 | 105.23 | 0.0055 |
| 0.15 | 0.1083 | 0.0460 | 0.6333 | 89.70 | 0.0084 |
| 0.2 | 0.0934 | 0.0410 | 0.6823 | 75.92 | 0.0119 |
| 0.3 | 0.0807 | 0.0348 | 0.7610 | 55.51 | 0.0251 |
| 0.5 | 0.0414 | 0.0169 | 0.8128 | 31.11 | 0.0867 |
| 0.7 | 0.0223 | 0.0095 | 0.7928 | 20.41 | 0.1490 |
| 1 | 0.0170 | 0.0067 | 0.7293 | 13.93 | 0.2123 |

## Table 9. Template-required comparison (Section IV): MAE / RMSE / Precision@10

MAE/RMSE: explicit rating track (all ratings 1–5); Precision@10: implicit ranking track (ratings ≥ 4). Both use the same per-user temporal leave-one-out.

| Algorithm | MAE | RMSE | Precision@10 |
|---|---:|---:|---:|
| Popularity | 1.0311 | 1.2300 | 0.0058 |
| UserKNN | 0.9094 | 1.1496 | 0.0094 |
| ItemKNN | 0.8976 | 1.1247 | 0.0074 |
| SVD | 0.8194 | 1.0387 | 0.0089 |
| Hybrid | 0.8392 | 1.0521 | 0.0089 |

## Table 10. Classical baselines across 3 seeds (mean ± std, ML-100K)

| Model | HR@10 | NDCG@10 | Precision@10 | MRR@10 | Coverage |
|---|---:|---:|---:|---:|---:|
| Popularity | 0.0584 ± 0.0000 | 0.0282 ± 0.0000 | 0.0058 ± 0.0000 | 0.0192 ± 0.0000 | 0.0442 ± 0.0000 |
| Item-KNN | 0.0743 ± 0.0000 | 0.0359 ± 0.0000 | 0.0074 ± 0.0000 | 0.0243 ± 0.0000 | 0.0968 ± 0.0000 |
| User-KNN | 0.0945 ± 0.0000 | 0.0427 ± 0.0000 | 0.0094 ± 0.0000 | 0.0272 ± 0.0000 | 0.2122 ± 0.0000 |
| SVD | 0.0892 ± 0.0000 | 0.0404 ± 0.0000 | 0.0089 ± 0.0000 | 0.0257 ± 0.0000 | 0.2764 ± 0.0000 |
| Hybrid | 0.0892 ± 0.0000 | 0.0410 ± 0.0000 | 0.0089 ± 0.0000 | 0.0265 ± 0.0000 | 0.2232 ± 0.0000 |
| ALS | 0.0888 ± 0.0025 | 0.0438 ± 0.0005 | 0.0089 ± 0.0002 | 0.0305 ± 0.0012 | 0.4131 ± 0.0065 |

## Table 11. ML-1M deep baselines — up to 3 seeds (budgets stated per row)

LightGCN trained 25 epochs; SASRec 5 epochs (reduced budget). No ML-1M hyperparameter search was performed: configs were transferred from ML-100K validation. Budgets differ, so the two rows are not a like-for-like model comparison.

| Model | HR@10 | NDCG@10 | MRR@10 | Coverage@10 | AvgPop@10 |
|---|---:|---:|---:|---:|---:|
| SASRec (3 seeds, 5 epochs (reduced)) | 0.1919 ± 0.0018 | 0.0961 ± 0.0009 | 0.0670 ± 0.0005 | 0.5013 ± 0.0083 | 657.90 ± 6.09 |
| LightGCN (3 seeds, 25 epochs) | 0.0695 ± 0.0002 | 0.0349 ± 0.0001 | 0.0245 ± 0.0002 | 0.2103 ± 0.0023 | 1483.44 ± 3.91 |

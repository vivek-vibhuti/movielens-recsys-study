"""
Stage B: model-vs-model paired significance tests on ML-100K.

For each deep model we average the PER-USER HR@10 / NDCG@10 across the three
seeds (2026/2027/2028), then compare models with a two-sided paired bootstrap
over users (10,000 resamples). This tests whether the accuracy ordering that
the point estimates suggest is statistically supported once seed variance is
taken into account.

Inputs:  scores/ml100k_<model>_s<seed>_k10.npz  (full-sort scores + ground truth)
Output:  significance_results.json / .md
"""
import itertools
import json
import os
import pathlib

import numpy as np

for _v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(_v, "6")

from debias_layer import K, per_user_metrics, paired_bootstrap
from recbole_tune import build_config

BASE = pathlib.Path(__file__).resolve().parent
SCORES = BASE / "scores"
MODELS = ["SASRec", "BERT4Rec", "LightGCN"]
SEEDS = [2026, 2027, 2028]
N_BOOT = 10000


def test_user_ids(model, seed):
    """Reconstruct the test-loader user order for this model/seed (no training)."""
    from recbole.data import create_dataset, data_preparation

    cfg = build_config("ml100k", model, 1, 1, {}, seed, max_len=50)
    dataset = create_dataset(cfg)
    _, _, test_data = data_preparation(cfg, dataset)
    uid_field = cfg["USER_ID_FIELD"]
    ids = []
    for interaction, _, _, _ in test_data:
        ids.append(interaction[uid_field].numpy())
    return np.concatenate(ids)


def load_per_user(model, seed):
    p = SCORES / f"ml100k_{model}_s{seed}_k10.npz"
    z = np.load(p)
    scores, gt, pop, n_items = z["scores"], z["gt"], z["pop"], int(z["n_items"])
    uid = test_user_ids(model, seed)
    if len(uid) != len(gt):
        raise RuntimeError(f"uid/gt length mismatch for {model} s{seed}: {len(uid)} vs {len(gt)}")
    order = np.argsort(uid, kind="stable")
    scores, gt = scores[order], gt[order]
    hit, ndcg, _ = per_user_metrics(scores.astype(np.float64), gt, pop, n_items, k=K)
    return hit, ndcg, gt


def main():
    per_model = {}
    gt_ref = None
    for m in MODELS:
        hits, ndcgs = [], []
        for s in SEEDS:
            h, n, gt = load_per_user(m, s)
            hits.append(h)
            ndcgs.append(n)
            if gt_ref is None:
                gt_ref = gt
            elif not np.array_equal(gt, gt_ref):
                raise RuntimeError(f"user alignment failed for {m} s{s}")
        per_model[m] = {"HR@10": np.mean(hits, axis=0),
                        "NDCG@10": np.mean(ndcgs, axis=0)}
        print(f"{m}: {len(hits[0])} users, mean NDCG@10 = {per_model[m]['NDCG@10'].mean():.4f}")

    results = {}
    lines = ["| Comparison | ΔNDCG@10 | p (NDCG) | ΔHR@10 | p (HR) | Significant at 0.05? |",
             "|---|---:|---:|---:|---:|---|"]
    for a, b in itertools.combinations(MODELS, 2):
        dn = per_model[a]["NDCG@10"] - per_model[b]["NDCG@10"]
        dh = per_model[a]["HR@10"] - per_model[b]["HR@10"]
        pn = paired_bootstrap(per_model[a]["NDCG@10"], per_model[b]["NDCG@10"],
                              N_BOOT, seed=0)
        ph = paired_bootstrap(per_model[a]["HR@10"], per_model[b]["HR@10"],
                              N_BOOT, seed=0)
        entry = {"delta_ndcg": float(dn.mean()), "p_ndcg": pn,
                 "delta_hr": float(dh.mean()), "p_hr": ph}
        results[f"{a} vs {b}"] = entry
        sig = "yes" if min(pn, ph) < 0.05 else "no"
        lines.append(f"| {a} vs {b} | {dn.mean():+.4f} | {pn:.4f} | "
                     f"{dh.mean():+.4f} | {ph:.4f} | {sig} |")

    md = "\n".join(lines)
    (BASE / "significance_results.md").write_text(md, encoding="utf-8")
    (BASE / "significance_results.json").write_text(
        json.dumps({"dataset": "ML-100K", "seeds": SEEDS, "n_boot": N_BOOT,
                    "aggregation": "per-user metrics averaged over seeds first",
                    "comparisons": results}, indent=2), encoding="utf-8")
    print("\n" + md)
    print(f"\nresults -> {BASE / 'significance_results.json'}")


if __name__ == "__main__":
    main()

"""
Novel contribution layered on top of a trained RecBole recommender.

    CDR -- Calibrated Debiasing Re-ranking

CDR is a post-hoc re-ranker applied to a model's full-sort scores. It
re-weights each item's score by an inverse-propensity factor so that
over-popular items are demoted:

    s'_ui = s_ui * ( p_ref / p_i )^lambda
    p_i    = train interaction frequency of item i / total interactions
    p_ref  = 1 / n_items                      (uniform reference)
    lambda = 0 -> original model; larger lambda -> stronger debiasing

Because lambda is one interpretable knob we can trace the
accuracy <-> bias Pareto frontier and select lambda with a
"do-no-harm" rule: the largest lambda whose NDCG@10 loss is <= 1%
relative to the unmodified model.

Ablation operators (same interface, different re-weighting):
    cdr     : s * (p_ref / p)^lambda            (ours, multiplicative)
    addpen  : s - lambda * log(p)               (additive popularity penalty)
    expo    : s / p^lambda                      (Steck-style exposure penalty)

Metrics: HR@10, NDCG@10 (accuracy)  +  ItemCoverage@10, AveragePopularity@10,
         TailPercentage@10 (beyond accuracy), matching RecBole's definitions.
Significance: paired bootstrap over users (1000 resamples).

IMPORTANT: OMP/MKL thread counts are set before torch import (see the
benchmark script for why).
"""
import argparse
import json
import os
import pathlib
import time
import warnings

_THREADS = int(os.environ.get("RECSYS_THREADS", "8"))
for _v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(_v, str(_THREADS))

import numpy as np
import torch

warnings.filterwarnings("ignore")

# PyTorch >= 2.6 defaults to weights_only=True; our checkpoints need False.
_orig_torch_load = torch.load


def _torch_load(*args, **kwargs):
    kwargs.setdefault("weights_only", False)
    return _orig_torch_load(*args, **kwargs)


torch.load = _torch_load

BASE = pathlib.Path(__file__).resolve().parent
DATA = BASE / "data"
RECBOLE_DIR = DATA / "recbole"
CKPT = BASE / "checkpoints"

LAMBDAS = [0.0, 0.02, 0.05, 0.1, 0.15, 0.2, 0.3, 0.5, 0.7, 1.0]
TAIL_RATIO = 0.2
K = 10


# --------------------------------------------------------------------------- #
def build_config(dataset, model_name, epochs, seed, batch_size, max_len=50,
                 stopping_step=5):
    torch.set_num_threads(_THREADS)
    from recbole.config import Config

    is_ce = model_name in ("SASRec", "BERT4Rec")
    config_dict = {
        "data_path": str(RECBOLE_DIR),
        "checkpoint_dir": str(CKPT),
        "seed": seed,
        "reproducibility": True,
        "device": "cuda" if torch.cuda.is_available() else "cpu",
        "train_batch_size": batch_size,
        "eval_batch_size": batch_size,
        "epochs": epochs,
        "stopping_step": stopping_step,
        # ---- frozen protocol: temporal leave-one-out, full-sort ranking ----
        "eval_args": {
            "split": {"LS": "valid_and_test"},
            "order": "TO",
            "group_by": "user",
            "mode": {"valid": "full", "test": "full"},
        },
        "metrics": ["Recall", "NDCG", "Hit", "MRR",
                    "ItemCoverage", "AveragePopularity", "TailPercentage"],
        "topk": [K],
        "tail_ratio": TAIL_RATIO,
        "show_progress": False,
        "MAX_ITEM_LIST_LENGTH": max_len,
        "load_col": {"inter": ["user_id", "item_id", "rating", "timestamp"]},
        "normalize_all": False,
    }
    if is_ce:
        config_dict["train_neg_sample_args"] = None
    return Config(model=model_name, dataset=dataset, config_dict=config_dict)


# --------------------------------------------------------------------------- #
def train_base(config):
    from recbole.data import create_dataset, data_preparation
    from recbole.utils import get_model, get_trainer, init_seed

    init_seed(config["seed"], True)
    dataset = create_dataset(config)
    train_data, valid_data, test_data = data_preparation(config, dataset)
    model = get_model(config["model"])(config, train_data._dataset).to(config["device"])
    trainer = get_trainer(config["MODEL_TYPE"], config["model"])(config, model)

    t0 = time.time()
    trainer.fit(train_data, valid_data, verbose=True, show_progress=False)
    train_s = round(time.time() - t0, 1)

    # restore the best-validation checkpoint before extracting scores
    temp = getattr(trainer, "temp_best_file", None)
    if temp and pathlib.Path(temp).exists():
        ckpt = torch.load(temp, map_location=config["device"])
        model.load_state_dict(ckpt["state_dict"])
        model.load_other_parameter(ckpt.get("other_parameter"))
    model.eval()
    return model, dataset, train_data, test_data, train_s


def extract_scores(model, test_data, device):
    """Full-sort scores with RecBole's own masking (padding item + seen items)."""
    model.eval()
    scores_all, pos_all = [], []
    with torch.no_grad():
        for batch in test_data:
            interaction, history_index, positive_u, positive_i = batch
            interaction = interaction.to(device)
            scores = model.full_sort_predict(interaction)
            if scores.dim() == 1:
                scores = scores.unsqueeze(0)
            scores[:, 0] = -np.inf
            if history_index is not None:
                try:
                    scores[history_index] = -np.inf
                except Exception:
                    scores.view(-1)[history_index.view(-1)] = -np.inf
            scores_all.append(scores.cpu().numpy())
            pos_all.append(positive_i.cpu().numpy())
    return np.vstack(scores_all).astype(np.float64), np.concatenate(pos_all)


# --------------------------------------------------------------------------- #
def per_user_metrics(adj, gt, pop, n_items, k=K, tail_ratio=TAIL_RATIO):
    """Return per-user HR, NDCG and the ranked top-k (for set-level metrics)."""
    n_users = adj.shape[0]
    top = np.argpartition(-adj, k, axis=1)[:, :k]
    rows = np.arange(n_users)[:, None]
    order = np.argsort(-adj[rows, top], axis=1)
    top = top[rows, order]

    hit = (top == gt[:, None]).any(axis=1).astype(np.float64)
    ranks = np.where(top == gt[:, None], np.arange(1, k + 1)[None, :], 0)
    first = ranks.max(axis=1)          # 0 when not found
    ndcg = np.where(first > 0, 1.0 / np.log2(first + 1), 0.0)
    return hit, ndcg, top


def set_metrics(top, pop, n_items, tail_ratio=TAIL_RATIO):
    coverage = len(np.unique(top)) / n_items
    avg_pop = float(pop[top].mean())
    cut = max(int(n_items * tail_ratio), 1)
    tail = np.zeros(n_items, dtype=bool)
    tail[np.argsort(pop)[:cut]] = True     # bottom `cut` by frequency
    tail_pct = float(tail[top].mean())
    return coverage, avg_pop, tail_pct


def summarise(adj, gt, pop, n_items, k=K):
    hit, ndcg, top = per_user_metrics(adj, gt, pop, n_items, k)
    cov, avg_pop, tail_pct = set_metrics(top, pop, n_items)
    return {
        "HR@10": float(hit.mean()),
        "NDCG@10": float(ndcg.mean()),
        "ItemCoverage@10": cov,
        "AveragePopularity@10": avg_pop,
        "TailPercentage@10": tail_pct,
    }, hit, ndcg, top


def item_popularity(train_dataset, n_items, iid_field):
    iid = train_dataset.inter_feat[iid_field].numpy()
    return np.bincount(iid, minlength=n_items).astype(np.float64)


# --------------------------------------------------------------------------- #
def apply_operator(name, scores, pop, total, n_items, lam):
    p = np.maximum(pop, 1e-12) / total
    if lam == 0.0:
        return scores
    if name == "cdr":
        # (p_ref / p)^lam  with p_ref = 1/n_items
        w = np.power((1.0 / n_items) / p, lam)
        return scores * w[None, :]
    if name == "addpen":
        # additive penalty; scale log-pop to a comparable range
        return scores - lam * np.log(p)[None, :]
    if name == "expo":
        return scores / np.power(p, lam)[None, :]
    raise ValueError(name)


def paired_bootstrap(a, b, n_boot=1000, seed=0):
    """Two-sided paired bootstrap p-value for mean(a) != mean(b)."""
    rng = np.random.default_rng(seed)
    d = a - b
    n = d.shape[0]
    obs = d.mean()
    idx = rng.integers(0, n, size=(n_boot, n))
    boot = d[idx].mean(axis=1)
    # two-sided p: fraction of resampled means on the other side of 0
    if obs >= 0:
        p = 2.0 * min((boot <= 0).mean(), (boot >= 0).mean())
    else:
        p = 2.0 * min((boot >= 0).mean(), (boot <= 0).mean())
    return float(min(p, 1.0))


# --------------------------------------------------------------------------- #
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dataset", default="ml100k")
    ap.add_argument("--model", default="SASRec")
    ap.add_argument("--epochs", type=int, default=100)
    ap.add_argument("--seed", type=int, default=2026)
    ap.add_argument("--batch-size", type=int, default=256)
    ap.add_argument("--max-len", type=int, default=50)
    ap.add_argument("--stopping-step", type=int, default=20)
    ap.add_argument("--min-rating", type=float, default=4.0)
    ap.add_argument("--operators", default="cdr,addpen,expo")
    ap.add_argument("--n-boot", type=int, default=1000)
    ap.add_argument("--out", default=None)
    args = ap.parse_args()

    # make sure the exported .inter exists and matches the rating threshold
    from recbole_benchmark import export_inter
    export_inter(args.dataset, args.min_rating)

    # ---- cached base scores: training is the expensive part, do it once ----
    cache_dir = BASE / "scores"
    cache_dir.mkdir(exist_ok=True)
    cache = cache_dir / f"{args.dataset}_{args.model}_k{K}.npz"

    if cache.exists():
        z = np.load(cache)
        scores, gt, pop, n_items = z["scores"], z["gt"], z["pop"], int(z["n_items"])
        train_s = float(z["train_s"])
        print(f"\n[cache] loaded {cache} ({scores.shape[0]} users x {scores.shape[1]} items)",
              flush=True)
    else:
        config = build_config(args.dataset, args.model, args.epochs, args.seed,
                              args.batch_size, args.max_len, args.stopping_step)
        model, dataset, train_data, test_data, train_s = train_base(config)
        n_items = dataset.item_num
        pop = item_popularity(train_data._dataset, n_items, config["ITEM_ID_FIELD"])
        print(f"\n[base] {args.model} on {args.dataset}: {n_items} items, "
              f"{int(pop.sum())} train interactions, train_time={train_s}s", flush=True)
        scores, gt = extract_scores(model, test_data, config["device"])
        np.savez_compressed(cache, scores=scores.astype(np.float32), gt=gt,
                            pop=pop, n_items=n_items, train_s=train_s)
        print(f"[scores] {scores.shape[0]} users x {scores.shape[1]} items -> {cache}",
              flush=True)

    total = float(pop.sum())

    # ---- validation scores for lambda selection (test stays untouched) ----
    val_cache = cache_dir / f"{args.dataset}_{args.model}_valid_k{K}.npz"
    if not val_cache.exists():
        raise FileNotFoundError(
            f"Missing validation scores {val_cache}. Run extract_valid_scores.py first.")
    vz = np.load(val_cache)
    vs, vg, vp, vn = vz["scores"], vz["gt"], vz["pop"], int(vz["n_items"])
    v_total = float(vp.sum())
    v_base, _, _, _ = summarise(vs, vg, vp, vn)

    base_m, base_hit, base_ndcg, base_top = summarise(scores, gt, pop, n_items)

    results = {
        "dataset": args.dataset, "model": args.model,
        "selection_split": "validation", "test_evaluations": 1,
        "train_seconds": train_s, "n_users": int(scores.shape[0]),
        "n_items": int(n_items), "base": base_m, "operators": {},
    }

    for op in args.operators.split(","):
        op = op.strip()

        # (1) Lambda sweep on VALIDATION and do-no-harm selection.
        vrows = []
        for lam in LAMBDAS:
            adj = apply_operator(op, vs, vp, v_total, vn, lam)
            m = summarise(adj, vg, vp, vn)[0]
            m["lambda"] = lam
            vrows.append(m)
        ok = [r for r in vrows
              if r["NDCG@10"] >= 0.99 * v_base["NDCG@10"]]
        chosen_lambda = max(ok, key=lambda r: r["lambda"])["lambda"] if ok else 0.0

        # (2) Apply the selected lambda to TEST exactly once.
        adj = apply_operator(op, scores, pop, total, n_items, chosen_lambda)
        cm, hit, ndcg, top = summarise(adj, gt, pop, n_items)

        d_ndcg = ndcg - base_ndcg
        d_hr = hit - base_hit
        rng = np.random.default_rng(args.seed)
        idx = rng.integers(0, scores.shape[0], size=(args.n_boot, scores.shape[0]))
        cov_d = np.array([
            len(np.unique(top[i])) / n_items - len(np.unique(base_top[i])) / n_items
            for i in idx
        ])

        results["operators"][op] = {
            "selected_lambda": chosen_lambda,
            "selected": {k: v for k, v in cm.items() if k != "lambda"},
            "selected_valid": next(r for r in vrows if r["lambda"] == chosen_lambda),
            "delta_ndcg": float(d_ndcg.mean()),
            "p_ndcg": paired_bootstrap(ndcg, base_ndcg, args.n_boot, args.seed),
            "p_hr": paired_bootstrap(hit, base_hit, args.n_boot, args.seed),
            "delta_coverage": float(cov_d.mean()),
            "p_coverage": float(min(1.0, 2 * min((cov_d <= 0).mean(), (cov_d >= 0).mean()))),
            # The sweep is on VALIDATION (selection split), never on test.
            "sweep": [{k: v for k, v in r.items()} for r in vrows],
        }

    # ------------------------------------------------------------------ #
    print("\n" + "=" * 104)
    print(f"CDR ablation on {args.dataset} / {args.model}")
    print("lambda selected on VALIDATION; test evaluated ONCE at the selected lambda")
    print("=" * 104)
    hdr = (f"{'operator':<9} {'lambda':>7} {'HR@10':>8} {'NDCG@10':>9} "
           f"{'Coverage':>9} {'AvgPop':>9} {'Tail%':>8}")
    print("\nLambda sweep on VALIDATION (selection split):")
    print(hdr)
    print("-" * 104)
    print(f"{'base':<9} {0.0:>7.2f} {v_base['HR@10']:>8.4f} {v_base['NDCG@10']:>9.4f} "
          f"{v_base['ItemCoverage@10']:>9.4f} {v_base['AveragePopularity@10']:>9.2f} "
          f"{v_base['TailPercentage@10']:>8.4f}")
    for op, blk in results["operators"].items():
        for r in blk["sweep"]:
            mark = "  <-- selected" if r["lambda"] == blk["selected_lambda"] else ""
            print(f"{op:<9} {r['lambda']:>7.2f} {r['HR@10']:>8.4f} {r['NDCG@10']:>9.4f} "
                  f"{r['ItemCoverage@10']:>9.4f} {r['AveragePopularity@10']:>9.2f} "
                  f"{r['TailPercentage@10']:>8.4f}{mark}")
        print("-" * 104)
    print("\nSelected configuration on TEST (evaluated once):")
    print(hdr)
    print("-" * 104)
    print(f"{'base':<9} {0.0:>7.2f} {base_m['HR@10']:>8.4f} {base_m['NDCG@10']:>9.4f} "
          f"{base_m['ItemCoverage@10']:>9.4f} {base_m['AveragePopularity@10']:>9.2f} "
          f"{base_m['TailPercentage@10']:>8.4f}")
    for op, blk in results["operators"].items():
        cm = blk["selected"]
        print(f"{op:<9} {blk['selected_lambda']:>7.2f} {cm['HR@10']:>8.4f} "
              f"{cm['NDCG@10']:>9.4f} {cm['ItemCoverage@10']:>9.4f} "
              f"{cm['AveragePopularity@10']:>9.2f} {cm['TailPercentage@10']:>8.4f}")

    print("\nSelected configuration (do-no-harm: NDCG loss <= 1%):")
    for op, blk in results["operators"].items():
        print(f"  {op:<8} lambda={blk['selected_lambda']:<5} "
              f"dNDCG={blk['delta_ndcg']:+.4f} (p={blk['p_ndcg']:.4f})  "
              f"dCoverage={blk['delta_coverage']:+.4f} (p={blk['p_coverage']:.4f})  "
              f"Tail%={blk['selected']['TailPercentage@10']:.4f}")
    print("=" * 104)

    out = args.out or str(BASE / f"debias_{args.dataset}_{args.model}.json")
    pathlib.Path(out).write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(f"\nresults -> {out}")


if __name__ == "__main__":
    main()

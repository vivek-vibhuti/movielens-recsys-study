"""
Small hyper-parameter search for the RecBole deep baselines.

Rules enforced here:
  * selection uses the VALIDATION split only;
  * the test split is evaluated exactly once, for the selected configuration;
  * the frozen protocol (temporal leave-one-out, ratings >= 4, full ranking,
    k = 10) is identical to recsys_eval.py and recbole_benchmark.py.

Two phases:
  1. search  - every grid point is trained with a reduced budget and scored on
               validation;
  2. final   - the winning configuration is retrained with the full budget and
               evaluated on test once.

The final model's full-sort scores are cached to scores/<dataset>_<model>_k10.npz
so the CDR debiasing experiments can reuse them without retraining.

Usage:
    python recbole_tune.py --dataset ml100k --model LightGCN
    python recbole_tune.py --dataset ml100k --model SASRec --final-epochs 150
"""
import argparse
import itertools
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

_orig_torch_load = torch.load


def _torch_load(*args, **kwargs):
    kwargs.setdefault("weights_only", False)
    return _orig_torch_load(*args, **kwargs)


torch.load = _torch_load

BASE = pathlib.Path(__file__).resolve().parent
RECBOLE_DIR = BASE / "data" / "recbole"
CKPT = BASE / "checkpoints"
SCORES = BASE / "scores"

K = 10
TAIL_RATIO = 0.2

# --------------------------------------------------------------------------- #
# Search spaces. Kept deliberately small: 4 points per model.
# --------------------------------------------------------------------------- #
GRIDS = {
    "LightGCN": {
        "learning_rate": [1e-3, 5e-4],
        "reg_weight": [1e-5, 1e-4],
    },
    "SASRec": {
        "learning_rate": [1e-3, 5e-4],
        "hidden_dropout_prob": [0.5, 0.3],
        "attn_dropout_prob": [0.5, 0.3],
    },
    "BERT4Rec": {
        "learning_rate": [1e-3, 5e-4],
        "hidden_dropout_prob": [0.5, 0.3],
        "attn_dropout_prob": [0.5, 0.3],
    },
}


def grid_points(model, coarse=False):
    """Cartesian product, but keep dropout pairs tied (4 points, not 8).

    With ``coarse=True`` only two joint configurations are evaluated for the
    Transformer models (higher LR + default dropout, lower LR + stronger
    dropout). This is the budget-conscious variant used when several jobs share
    the CPU; it still varies both learning rate and regularisation.
    """
    if model == "LightGCN":
        if coarse:
            return [{"learning_rate": 1e-3, "reg_weight": 1e-5},
                    {"learning_rate": 5e-4, "reg_weight": 1e-4}]
        return [{"learning_rate": lr, "reg_weight": reg}
                for lr, reg in itertools.product(GRIDS[model]["learning_rate"],
                                                 GRIDS[model]["reg_weight"])]
    if coarse:
        return [
            {"learning_rate": 1e-3, "hidden_dropout_prob": 0.5,
             "attn_dropout_prob": 0.5},
            {"learning_rate": 5e-4, "hidden_dropout_prob": 0.3,
             "attn_dropout_prob": 0.3},
        ]
    pts = []
    for lr in GRIDS[model]["learning_rate"]:
        for p in GRIDS[model]["hidden_dropout_prob"]:
            pts.append({"learning_rate": lr,
                        "hidden_dropout_prob": p,
                        "attn_dropout_prob": p})
    return pts


# --------------------------------------------------------------------------- #
def build_config(dataset, model_name, epochs, stopping_step, overrides, seed=2026,
                 batch_size=256, max_len=50):
    torch.set_num_threads(_THREADS)
    from recbole.config import Config

    is_ce = model_name in ("SASRec", "BERT4Rec")
    cfg = {
        "data_path": str(RECBOLE_DIR),
        "checkpoint_dir": str(CKPT),
        "seed": seed,
        "reproducibility": True,
        "device": "cuda" if torch.cuda.is_available() else "cpu",
        "train_batch_size": batch_size,
        "eval_batch_size": batch_size,
        "epochs": epochs,
        "stopping_step": stopping_step,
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
        cfg["train_neg_sample_args"] = None
    cfg.update(overrides)
    return Config(model=model_name, dataset=dataset, config_dict=cfg)


def train_once(config, want_scores=False, log_prefix="", patience_log=True):
    """Train, return (valid_score, valid_result, test_result|None, extras)."""
    from recbole.data import create_dataset, data_preparation
    from recbole.utils import get_model, get_trainer, init_seed

    init_seed(config["seed"], True)
    dataset = create_dataset(config)
    train_data, valid_data, test_data = data_preparation(config, dataset)

    model = get_model(config["model"])(config, train_data._dataset).to(config["device"])
    trainer = get_trainer(config["MODEL_TYPE"], config["model"])(config, model)

    curve = []
    t0 = time.time()

    def _log(epoch_idx, valid_score):
        curve.append((int(epoch_idx), float(valid_score)))
        if patience_log and (epoch_idx % 10 == 0 or epoch_idx < 3):
            print(f"      {log_prefix}epoch {epoch_idx:>3} valid={valid_score:.4f} "
                  f"({time.time() - t0:.0f}s)", flush=True)

    best_valid, best_valid_result = trainer.fit(
        train_data, valid_data, verbose=False, show_progress=False,
        callback_fn=_log)
    train_s = time.time() - t0

    test_result = None
    scores = None
    if want_scores:
        test_result = trainer.evaluate(test_data, load_best_model=True,
                                       show_progress=False)
        test_result = {k: (float(v) if isinstance(v, (int, float, np.floating)) else v)
                       for k, v in test_result.items()}
        scores, gt, pop = _extract(model, test_data, config["device"], dataset,
                                   train_data, config)
        extras = {"scores": scores, "gt": gt, "pop": pop,
                  "n_items": int(dataset.item_num), "train_s": train_s}
    else:
        extras = {"train_s": train_s}

    extras["best_valid"] = float(best_valid)
    extras["best_valid_result"] = {k: float(v) for k, v in best_valid_result.items()}
    extras["curve"] = curve
    return float(best_valid), best_valid_result, test_result, extras


def _extract(model, test_data, device, dataset, train_data, config):
    model.eval()
    scores_all, pos_all = [], []
    with torch.no_grad():
        for batch in test_data:
            interaction, history_index, positive_u, positive_i = batch
            interaction = interaction.to(device)
            s = model.full_sort_predict(interaction)
            if s.dim() == 1:
                s = s.unsqueeze(0)
            # mask self (first column) and history
            s[:, 0] = -np.inf
            if history_index is not None:
                # history_index is a tensor of indices to mask in the item dimension
                # for RecBole full-sort, we mask per user: history_index shape (batch, n_hist)
                # the current implementation assigns -inf along the item axis
                try:
                    s[history_index] = -np.inf
                except Exception:
                    # fallback: flatten and mask
                    s.view(-1)[history_index.view(-1)] = -np.inf
            scores_all.append(s.cpu().numpy())
            pos_all.append(positive_i.cpu().numpy())
    iid = train_data._dataset.inter_feat[config["ITEM_ID_FIELD"]].numpy()
    pop = np.bincount(iid, minlength=dataset.item_num).astype(np.float64)
    return (np.vstack(scores_all).astype(np.float32),
            np.concatenate(pos_all), pop)


# --------------------------------------------------------------------------- #
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dataset", default="ml100k")
    ap.add_argument("--model", required=True)
    ap.add_argument("--search-epochs", type=int, default=50)
    ap.add_argument("--search-patience", type=int, default=10)
    ap.add_argument("--final-epochs", type=int, default=150)
    ap.add_argument("--final-patience", type=int, default=25)
    ap.add_argument("--seed", type=int, default=2026)
    ap.add_argument("--max-len", type=int, default=50)
    ap.add_argument("--out", default=None)
    ap.add_argument("--coarse", action="store_true",
                    help="use 2 joint LR/dropout points for Transformers")
    args = ap.parse_args()

    SCORES.mkdir(exist_ok=True)
    out = pathlib.Path(args.out or BASE / f"tuning_{args.dataset}_{args.model}.json")

    points = grid_points(args.model, coarse=args.coarse)
    print(f"\n{'='*88}\nTUNING {args.model} on {args.dataset}: {len(points)} configurations\n"
          f"  search: epochs={args.search_epochs} patience={args.search_patience}\n"
          f"  final : epochs={args.final_epochs} patience={args.final_patience}\n{'='*88}",
          flush=True)

    trials = []
    best_idx, best_score = -1, -np.inf
    for i, pt in enumerate(points):
        print(f"\n  [{i+1}/{len(points)}] {pt}", flush=True)
        cfg = build_config(args.dataset, args.model, args.search_epochs,
                           args.search_patience, pt, args.seed, max_len=args.max_len)
        valid_score, valid_result, _, extras = train_once(
            cfg, want_scores=False, log_prefix=f"[{i+1}] ")
        trials.append({"config": pt, "valid_score": valid_score,
                       "valid_result": extras["best_valid_result"],
                       "train_seconds": round(extras["train_s"], 1),
                       "curve": extras["curve"]})
        print(f"      -> valid NDCG@10 = {valid_result.get('ndcg@10', float('nan')):.4f} "
              f"(score {valid_score:.4f}, {extras['train_s']:.0f}s)", flush=True)
        if valid_score > best_score:
            best_score, best_idx = valid_score, i

    best_pt = points[best_idx]
    print(f"\n  selected config (by validation): {best_pt}", flush=True)

    # ---- final run: full budget, test evaluated ONCE ----
    print(f"\n  final run with {best_pt}", flush=True)
    cfg = build_config(args.dataset, args.model, args.final_epochs,
                       args.final_patience, best_pt, args.seed, max_len=args.max_len)
    valid_score, valid_result, test_result, extras = train_once(
        cfg, want_scores=True, log_prefix="final ")

    np.savez_compressed(SCORES / f"{args.dataset}_{args.model}_k{K}.npz",
                        scores=extras["scores"], gt=extras["gt"],
                        pop=extras["pop"], n_items=extras["n_items"],
                        train_s=extras["train_s"])

    payload = {
        "dataset": args.dataset,
        "model": args.model,
        "search_epochs": args.search_epochs,
        "search_patience": args.search_patience,
        "final_epochs": args.final_epochs,
        "final_patience": args.final_patience,
        "seed": args.seed,
        "max_len": args.max_len,
        "trials": trials,
        "selected_config": best_pt,
        "selected_valid_score": valid_score,
        "selected_valid_result": {k: float(v) for k, v in valid_result.items()},
        "test_result": test_result,
        "final_train_seconds": round(extras["train_s"], 1),
        "final_epochs_run": len(extras["curve"]),
        "final_best_epoch": max(extras["curve"], key=lambda x: x[1])[0] if extras["curve"] else -1,
    }
    out.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    print(f"\n{'='*88}")
    print(f"{args.model} on {args.dataset} — TUNED RESULT (test, evaluated once)")
    print(f"{'='*88}")
    for key in ("recall@10", "ndcg@10", "hit@10", "mrr@10",
                "itemcoverage@10", "averagepopularity@10", "tailpercentage@10"):
        if key in test_result:
            print(f"  {key:<22} {test_result[key]:.4f}")
    print(f"  epochs_run             {payload['final_epochs_run']}")
    print(f"  best_epoch             {payload['final_best_epoch']}")
    print(f"  train_seconds          {payload['final_train_seconds']}")
    print(f"  config                 {best_pt}")
    print(f"{'='*88}\nresults -> {out}\n", flush=True)


if __name__ == "__main__":
    main()

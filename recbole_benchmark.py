"""
RecBole benchmark: SASRec, BERT4Rec, LightGCN under the SAME frozen protocol
used in recsys_eval.py (per-user temporal leave-one-out, order=TO, split=LS).

Data is written as RecBole atomic `.inter` files; RecBole then applies the
leave-one-out split itself, so the protocol is identical across model families.

Metrics: accuracy (Recall, NDCG, Hit, MRR) + beyond-accuracy
         (ItemCoverage, AveragePopularity, TailPercentage).

IMPORTANT (Windows/CPU): OMP/MKL thread counts must be set BEFORE torch is
imported, otherwise MKL and OpenMP disagree and the process can die with an
access violation (0xC0000005). See `_configure_threads`.
"""
import argparse
import json
import os
import pathlib
import time
import warnings

# --- must happen before `import torch` ------------------------------------- #
_THREADS = int(os.environ.get("RECSYS_THREADS", "8"))
for _v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(_v, str(_THREADS))

import numpy as np
import torch

warnings.filterwarnings("ignore")

# PyTorch >= 2.6 defaults torch.load(weights_only=True), but RecBole checkpoints
# contain numpy scalars. Trust our own checkpoints and restore the old default.
_orig_torch_load = torch.load


def _torch_load(*args, **kwargs):
    kwargs.setdefault("weights_only", False)
    return _orig_torch_load(*args, **kwargs)


torch.load = _torch_load

BASE = pathlib.Path(__file__).resolve().parent
DATA = BASE / "data"
RECBOLE_DIR = DATA / "recbole"
CKPT = BASE / "checkpoints"

ACC_KEYS = ["Recall@10", "NDCG@10", "Hit@10", "MRR@10"]
BEYOND_KEYS = ["itemcoverage@10", "averagepopularity@10", "tailpercentage@10"]


# --------------------------------------------------------------------------- #
# 1. Export MovieLens to RecBole `.inter` format
# --------------------------------------------------------------------------- #
def _read_ml100k():
    root = DATA / "ml-100k"
    rows = []
    with open(root / "u.data", encoding="latin-1") as f:
        for line in f:
            u, i, r, t = line.strip().split("\t")
            rows.append((int(u), int(i), float(r), int(t)))
    return rows


def _read_ml1m():
    root = DATA / "ml-1m"
    rows = []
    with open(root / "ratings.dat", encoding="latin-1") as f:
        for line in f:
            u, i, r, t = line.strip().split("::")
            rows.append((int(u), int(i), float(r), int(t)))
    return rows


def export_inter(dataset: str, min_rating: float = 4.0) -> pathlib.Path:
    # RecBole expects: <data_path>/<dataset>/<dataset>.inter
    ds_dir = RECBOLE_DIR / dataset
    ds_dir.mkdir(parents=True, exist_ok=True)
    rows = _read_ml100k() if dataset == "ml100k" else _read_ml1m()
    n_raw = len(rows)
    if min_rating > 0:
        rows = [r for r in rows if r[2] >= min_rating]
    out = ds_dir / f"{dataset}.inter"
    with open(out, "w", encoding="utf-8", newline="") as f:
        f.write("user_id:token\titem_id:token\trating:float\ttimestamp:float\n")
        for u, i, r, t in rows:
            f.write(f"{u}\t{i}\t{r}\t{t}\n")
    print(f"[data] {dataset}: {len(rows)}/{n_raw} interactions "
          f"(rating >= {min_rating}) -> {out}", flush=True)
    return out


# --------------------------------------------------------------------------- #
# 2. Run one model on one dataset
# --------------------------------------------------------------------------- #
def run_model(dataset: str, model_name: str, epochs: int, seed: int,
              batch_size: int = 256, max_len: int = 50,
              stopping_step: int = 5, lr: float = 0.001):
    from recbole.config import Config
    from recbole.data import create_dataset, data_preparation
    from recbole.utils import get_model, get_trainer, init_seed

    torch.set_num_threads(_THREADS)
    init_seed(seed, True)

    # CE-loss sequential models must not use negative sampling
    is_ce = model_name in ("SASRec", "BERT4Rec")
    config_dict = {
        "data_path": str(RECBOLE_DIR),
        "checkpoint_dir": str(CKPT),
        "seed": seed,
        "reproducibility": True,
        "device": "cuda" if torch.cuda.is_available() else "cpu",
        "train_batch_size": batch_size,
        "eval_batch_size": batch_size,
        "learning_rate": lr,
        "epochs": epochs,
        "stopping_step": stopping_step,
        # ---- the frozen protocol: temporal leave-one-out, full-sort ranking ----
        "eval_args": {
            "split": {"LS": "valid_and_test"},
            "order": "TO",
            "group_by": "user",
            "mode": {"valid": "full", "test": "full"},
        },
        "metrics": ["Recall", "NDCG", "Hit", "MRR",
                    "ItemCoverage", "AveragePopularity", "TailPercentage"],
        "topk": [10],
        "tail_ratio": 0.2,
        "show_progress": False,
        "MAX_ITEM_LIST_LENGTH": max_len,
        # RecBole's default load_col only loads user/item
        "load_col": {"inter": ["user_id", "item_id", "rating", "timestamp"]},
        "normalize_all": False,
    }
    if is_ce:
        config_dict["train_neg_sample_args"] = None

    config = Config(model=model_name, dataset=dataset, config_dict=config_dict)
    dataset_obj = create_dataset(config)
    train_data, valid_data, test_data = data_preparation(config, dataset_obj)

    model = get_model(model_name)(config, train_data._dataset).to(config["device"])
    trainer = get_trainer(config["MODEL_TYPE"], config["model"])(config, model)

    t0 = time.time()
    curve = []

    def _log_epoch(epoch_idx, valid_score):
        curve.append((int(epoch_idx), float(valid_score)))
        if epoch_idx % 5 == 0 or epoch_idx < 3:
            print(f"    epoch {epoch_idx:>3}  valid={valid_score:.4f}  "
                  f"elapsed={time.time() - t0:.0f}s", flush=True)

    best_valid_score, best_valid_result = trainer.fit(
        train_data, valid_data, verbose=False, show_progress=False,
        callback_fn=_log_epoch)
    train_s = time.time() - t0
    result = trainer.evaluate(test_data, load_best_model=True, show_progress=False)
    result = {k: (float(v) if isinstance(v, (int, float, np.floating)) else v)
              for k, v in result.items()}
    result["_train_seconds"] = round(train_s, 1)
    result["_best_valid_score"] = float(best_valid_score)
    result["_epochs_run"] = len(curve)
    result["_best_epoch"] = max(curve, key=lambda x: x[1])[0] if curve else -1
    result["_valid_curve"] = curve
    result["_n_users"] = int(dataset_obj.user_num)
    result["_n_items"] = int(dataset_obj.item_num)
    result["_n_train"] = int(train_data.dataset.inter_num)
    result["_max_len"] = max_len
    result["_epochs"] = epochs
    return result


def _fmt(res):
    acc = "  ".join(f"{k}={res[k]:.4f}" for k in ACC_KEYS if k in res)
    bey = "  ".join(f"{k}={res[k]:.4f}" for k in BEYOND_KEYS if k in res)
    return acc + "\n    " + bey


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datasets", default="ml100k")
    ap.add_argument("--models", default="SASRec,BERT4Rec,LightGCN")
    ap.add_argument("--epochs", type=int, default=100)
    ap.add_argument("--seed", type=int, default=2026)
    ap.add_argument("--batch-size", type=int, default=256)
    ap.add_argument("--max-len", type=int, default=50)
    ap.add_argument("--stopping-step", type=int, default=20)
    ap.add_argument("--min-rating", type=float, default=4.0)
    ap.add_argument("--lr", type=float, default=0.001)
    ap.add_argument("--out", default=str(BASE / "recbole_results.json"))
    args = ap.parse_args()

    for ds in args.datasets.split(","):
        export_inter(ds.strip(), args.min_rating)

    out_path = pathlib.Path(args.out)
    all_results = json.loads(out_path.read_text(encoding="utf-8")) if out_path.exists() else {}

    for ds in args.datasets.split(","):
        ds = ds.strip()
        for mn in args.models.split(","):
            mn = mn.strip()
            print(f"\n=== {mn} on {ds} (epochs={args.epochs}, max_len={args.max_len}) ===",
                  flush=True)
            try:
                res = run_model(ds, mn, args.epochs, args.seed, args.batch_size,
                                args.max_len, args.stopping_step, args.lr)
                all_results.setdefault(ds, {})[mn] = res
                print("  " + _fmt(res))
                print(f"  train_time={res['_train_seconds']}s  "
                      f"best_valid={res['_best_valid_score']:.4f}", flush=True)
            except Exception as exc:
                import traceback
                traceback.print_exc()
                all_results.setdefault(ds, {})[mn] = {"error": repr(exc)}
            # save after every model so a later crash keeps earlier results
            out_path.write_text(json.dumps(all_results, indent=2), encoding="utf-8")

    print(f"\nresults -> {out_path}")


if __name__ == "__main__":
    main()

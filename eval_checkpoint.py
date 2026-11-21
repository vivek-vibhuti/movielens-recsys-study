"""Evaluate a saved RecBole checkpoint on the frozen test split, once.

Used to recover the best-validation BERT4Rec checkpoint from a run that was
stopped to free CPU for the hyper-parameter search.
"""
import argparse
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
_orig = torch.load
def _load(*a, **k):
    k.setdefault("weights_only", False)
    return _orig(*a, **k)
torch.load = _load

BASE = pathlib.Path(__file__).resolve().parent


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="BERT4Rec")
    ap.add_argument("--dataset", default="ml100k")
    ap.add_argument("--checkpoint", required=True)
    ap.add_argument("--max-len", type=int, default=50)
    ap.add_argument("--out", default=None)
    ap.add_argument("--save-scores", action="store_true")
    args = ap.parse_args()

    torch.set_num_threads(_THREADS)
    from recbole.config import Config
    from recbole.data import create_dataset, data_preparation
    from recbole.utils import get_model, get_trainer, init_seed

    cfgd = {
        "data_path": str(BASE / "data" / "recbole"),
        "checkpoint_dir": str(BASE / "checkpoints"),
        "seed": 2026,
        "reproducibility": True,
        "device": "cuda" if torch.cuda.is_available() else "cpu",
        "train_batch_size": 256,
        "eval_batch_size": 256,
        "eval_args": {"split": {"LS": "valid_and_test"}, "order": "TO",
                      "group_by": "user", "mode": {"valid": "full", "test": "full"}},
        "metrics": ["Recall", "NDCG", "Hit", "MRR", "ItemCoverage",
                    "AveragePopularity", "TailPercentage"],
        "topk": [10],
        "tail_ratio": 0.2,
        "show_progress": False,
        "MAX_ITEM_LIST_LENGTH": args.max_len,
        "load_col": {"inter": ["user_id", "item_id", "rating", "timestamp"]},
        "normalize_all": False,
    }
    if args.model in ("SASRec", "BERT4Rec"):
        cfgd["train_neg_sample_args"] = None
    cfg = Config(model=args.model, dataset=args.dataset, config_dict=cfgd)

    init_seed(cfg["seed"], True)
    ds = create_dataset(cfg)
    tr, va, te = data_preparation(cfg, ds)
    model = get_model(cfg["model"])(cfg, tr._dataset).to(cfg["device"])
    trainer = get_trainer(cfg["MODEL_TYPE"], cfg["model"])(cfg, model)
    # Trainer.fit() normally registers this; do it manually for eval-only use.
    trainer.eval_collector.data_collect(tr)

    ck = torch.load(args.checkpoint, map_location="cpu")
    model.load_state_dict(ck["state_dict"])
    if ck.get("other_parameter"):
        model.load_other_parameter(ck["other_parameter"])
    model.eval()

    t0 = time.time()
    res = trainer.evaluate(te, load_best_model=False, show_progress=False)
    res = {k: float(v) for k, v in res.items() if isinstance(v, (int, float, np.floating))}
    print(f"\n=== {args.model} / {args.dataset}: checkpoint {pathlib.Path(args.checkpoint).name} (test, once) ===")
    for k in ("recall@10", "ndcg@10", "hit@10", "mrr@10",
              "itemcoverage@10", "averagepopularity@10", "tailpercentage@10"):
        if k in res:
            print(f"  {k:<22} {res[k]:.4f}")
    print(f"  eval_seconds {time.time()-t0:.1f}")

    payload = {"dataset": args.dataset, "model": args.model,
               "checkpoint": args.checkpoint, "test_result": res}
    out = pathlib.Path(args.out or BASE / f"checkpoint_eval_{args.dataset}_{args.model}.json")
    out.write_text(__import__("json").dumps(payload, indent=2), encoding="utf-8")
    print(f"results -> {out}")

    if args.save_scores:
        from debias_layer import extract_scores
        scores, gt = extract_scores(model, te, cfg["device"])
        iid = tr._dataset.inter_feat[cfg["ITEM_ID_FIELD"]].numpy()
        pop = np.bincount(iid, minlength=ds.item_num).astype(np.float64)
        sc = BASE / "scores"
        sc.mkdir(exist_ok=True)
        p = sc / f"{args.dataset}_{args.model}_k10.npz"
        np.savez_compressed(p, scores=scores.astype(np.float32), gt=gt, pop=pop,
                            n_items=ds.item_num, train_s=0.0)
        print(f"scores -> {p}")


if __name__ == "__main__":
    main()

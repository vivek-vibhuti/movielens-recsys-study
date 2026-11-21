"""
Extract validation full-sort scores from the final full-grid checkpoints.

Used to select the CDR debiasing strength lambda on VALIDATION only, so the
test split stays untouched until the final evaluation.
"""
import argparse
import json
import pathlib

import numpy as np
import torch

_orig = torch.load
def _load(*a, **k):
    k.setdefault("weights_only", False)
    return _orig(*a, **k)
torch.load = _load

from recbole_tune import BASE, SCORES, K, build_config, _extract


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dataset", default="ml100k")
    ap.add_argument("--model", required=True)
    ap.add_argument("--checkpoint", required=True)
    ap.add_argument("--seed", type=int, default=2026)
    args = ap.parse_args()

    cfgj = json.loads((BASE / f"tuning_{args.dataset}_{args.model}_full.json")
                      .read_text(encoding="utf-8"))
    selected = cfgj["selected_config"]

    cfg = build_config(args.dataset, args.model, 1, 1, selected, args.seed,
                       max_len=50)
    from recbole.data import create_dataset, data_preparation
    from recbole.utils import get_model, init_seed
    init_seed(cfg["seed"], True)
    dataset = create_dataset(cfg)
    train_data, valid_data, _ = data_preparation(cfg, dataset)
    model = get_model(cfg["model"])(cfg, train_data._dataset).to(cfg["device"])
    ck = torch.load(args.checkpoint, map_location=cfg["device"])
    model.load_state_dict(ck["state_dict"])
    if ck.get("other_parameter"):
        model.load_other_parameter(ck["other_parameter"])
    model.eval()

    scores, gt, pop = _extract(model, valid_data, cfg["device"], dataset,
                               train_data, cfg)
    SCORES.mkdir(exist_ok=True)
    out = SCORES / f"{args.dataset}_{args.model}_valid_k{K}.npz"
    np.savez_compressed(out, scores=scores.astype(np.float32), gt=gt, pop=pop,
                        n_items=dataset.item_num)
    print(f"validation scores -> {out}  ({scores.shape[0]} users x {scores.shape[1]} items)")


if __name__ == "__main__":
    main()

"""
One-off: record the test-loader user order and the item token->original map
for each deep model, so the web backend can map score rows to MovieLens ids
without importing RecBole or PyTorch at runtime.
Run with the base Python that has RecBole installed:
    python webapp_demo/tools/build_uid_maps.py
"""
import json
import pathlib
import sys

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
DATA = ROOT / "webapp_demo" / "data"

from recbole_tune import build_config          # noqa: E402
from recbole.data import create_dataset, data_preparation   # noqa: E402


def to_int(x):
    try:
        return int(x)
    except (TypeError, ValueError):
        return None


for model in ("SASRec", "BERT4Rec", "LightGCN"):
    cfg = build_config("ml100k", model, 1, 1, {}, 2026, max_len=50)
    ds = create_dataset(cfg)
    tr, va, te = data_preparation(cfg, ds)

    uids = []
    for interaction, _, _, _ in te:
        uids.append(interaction[cfg["USER_ID_FIELD"]].numpy())
    uids = np.concatenate(uids)

    user_t2o = {to_int(tok): to_int(orig) for orig, tok in ds.field2token_id["user_id"].items()}
    item_t2o = {to_int(tok): to_int(orig) for orig, tok in ds.field2token_id["item_id"].items()}
    user_t2o.pop(None, None)
    item_t2o.pop(None, None)

    order = [user_t2o[int(u)] for u in uids]
    (DATA / f"uid_order_{model}.json").write_text(json.dumps(order), encoding="utf-8")
    (DATA / f"item_map_{model}.json").write_text(json.dumps(item_t2o), encoding="utf-8")
    print(f"{model}: {len(order)} test users, {len(item_t2o)} items mapped")

"""
Reconstruct user/item token maps WITHOUT RecBole or torch.

RecBole assigns token ids in order of first appearance (1-based, [PAD]=0) and
splits by timestamp with a STABLE sort (file order breaks ties). We rebuild
that and verify against each cached score file.
"""
import collections
import json
import pathlib

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[2]
DATA = ROOT / "webapp_demo" / "data"
RAW = ROOT / "data" / "ml-100k" / "u.data"

rows = []
for seq, line in enumerate(l for l in RAW.open(encoding="latin-1") if l.strip()):
    u, i, r, t = line.split("\t")[:4]
    if float(r) >= 4:
        rows.append((int(u), int(i), int(t), seq))

user_tok, item_tok, per_user = {}, {}, {}
for u, i, t, seq in rows:
    user_tok.setdefault(u, len(user_tok) + 1)
    item_tok.setdefault(i, len(item_tok) + 1)
    per_user.setdefault(u, []).append((t, seq, i))

held = {}
for u, items in per_user.items():
    items.sort(key=lambda x: (x[0], x[1]))       # timestamp, then file order
    if len(items) >= 2:
        held[u] = items[-1][2]

item_t2o = {v: k for k, v in item_tok.items()}
expected = collections.Counter(held.values())
eval_users = sorted(held, key=lambda u: user_tok[u])
print(f"users with test item: {len(eval_users)}  items: {len(item_tok)}  "
      f"held-out multiset unique: {len(expected)}")

for model in ("SASRec", "BERT4Rec", "LightGCN"):
    gt = np.load(DATA / f"ml100k_{model}_k10.npz")["gt"]
    mapped = collections.Counter(item_t2o.get(int(g)) for g in gt)
    print(f"{model}: multiset equal={mapped == expected}")

    hits = sum(item_t2o.get(int(gt[r])) == held[u] for r, u in enumerate(eval_users))
    print(f"  ascending-user order match: {hits}/{len(gt)}")

    # try a few ordering hypotheses to locate the loader order
    cands = {
        "desc_user": sorted(held, key=lambda u: -user_tok[u]),
        "asc_n_items": sorted(held, key=lambda u: (len(per_user[u]), user_tok[u])),
        "desc_n_items": sorted(held, key=lambda u: (-len(per_user[u]), user_tok[u])),
        "asc_last_ts": sorted(held, key=lambda u: (max(x[0] for x in per_user[u]), user_tok[u])),
        "desc_last_ts": sorted(held, key=lambda u: (-max(x[0] for x in per_user[u]), user_tok[u])),
    }
    for name, order in cands.items():
        h = sum(item_t2o.get(int(gt[r])) == held[u] for r, u in enumerate(order))
        print(f"  {name}: {h}/{len(gt)}")

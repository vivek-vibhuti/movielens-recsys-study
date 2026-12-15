"""Separate item-map errors from row-order errors using multiset comparison."""
import collections
import json
import pathlib

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[2]
DATA = ROOT / "webapp_demo" / "data"
RAW = ROOT / "data" / "ml-100k" / "u.data"

rows = []
for line in RAW.open(encoding="latin-1"):
    if not line.strip():
        continue
    u, i, r, t = line.split("\t")[:4]
    if float(r) >= 4:
        rows.append((int(u), int(i), int(t)))

item_tok, per_user = {}, {}
for u, i, t in rows:
    item_tok.setdefault(i, len(item_tok) + 1)
    per_user.setdefault(u, []).append((t, i))
held = {}
for u, items in per_user.items():
    items.sort()
    if len(items) >= 2:
        held[u] = items[-1][1]
item_t2o = {v: k for k, v in item_tok.items()}

expected = collections.Counter(held.values())
print("held-out multiset size:", sum(expected.values()), "unique:", len(expected))

for model in ("SASRec", "BERT4Rec", "LightGCN"):
    gt = np.load(DATA / f"ml100k_{model}_k10.npz")["gt"]
    mapped = collections.Counter(item_t2o.get(int(g)) for g in gt)
    same = mapped == expected
    overlap = sum((mapped & expected).values())
    print(f"{model}: multiset equal={same}  overlap={overlap}/{len(gt)}")

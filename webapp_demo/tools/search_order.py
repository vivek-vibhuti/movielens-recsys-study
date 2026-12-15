"""Search plausible split tie-break and row-order hypotheses against cached gt."""
import collections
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
item_t2o = {v: k for k, v in item_tok.items()}

def held_for(keyfn):
    out = {}
    for u, items in per_user.items():
        s = sorted(items, key=keyfn)
        if len(s) >= 2:
            out[u] = s[-1][2]
    return out

def order_for(held, mode, user_tok):
    if mode == "asc_user":
        return sorted(held, key=lambda u: user_tok[u])
    if mode == "file_pos":
        pos = {u: max(x[1] for x in per_user[u]) for u in held}
        return sorted(held, key=lambda u: pos[u])
    if mode == "desc_user":
        return sorted(held, key=lambda u: -user_tok[u])
    raise ValueError

keys = {
    "ts+seq": lambda x: (x[0], x[1]),
    "ts+item": lambda x: (x[0], x[2]),
    "file": lambda x: x[1],
}

for kname, kf in keys.items():
    held = held_for(kf)
    exp = collections.Counter(held.values())
    print(f"\n[held-out rule: {kname}] users={len(held)} unique_items={len(exp)}")
    for model in ("SASRec", "BERT4Rec", "LightGCN"):
        gt = np.load(DATA / f"ml100k_{model}_k10.npz")["gt"]
        mapped = collections.Counter(item_t2o.get(int(g)) for g in gt)
        line = f"  {model:<9} multiset={mapped == exp}"
        for mode in ("asc_user", "file_pos"):
            order = order_for(held, mode, user_tok)
            hits = sum(item_t2o.get(int(gt[r])) == held[u] for r, u in enumerate(order))
            line += f"  {mode}={hits}"
        print(line)

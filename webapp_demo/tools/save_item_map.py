"""Save the shared item token->original map (first-appearance order)."""
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[2]
DATA = ROOT / "webapp_demo" / "data"
RAW = ROOT / "data" / "ml-100k" / "u.data"

item_tok = {}
for line in RAW.open(encoding="latin-1"):
    if not line.strip():
        continue
    u, i, r, t = line.split("\t")[:4]
    if float(r) >= 4:
        item_tok.setdefault(int(i), len(item_tok) + 1)

item_t2o = {v: k for k, v in item_tok.items()}
(DATA / "item_map_shared.json").write_text(json.dumps(item_t2o), encoding="utf-8")
print("saved", len(item_t2o), "item mappings")

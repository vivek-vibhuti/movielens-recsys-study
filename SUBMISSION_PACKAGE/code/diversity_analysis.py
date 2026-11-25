"""
Ma'am's 'good to add' items: Intra-List Diversity (ILD) and genre-level
analysis of the top-10 recommendations, computed from the actual result scores.
"""
import json
import pathlib

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from recsys_eval import (load_ml100k, build_index, temporal_split, to_sparse,
                         fit_and_score, Popularity, SVDCF)
from recbole_tune import build_config

BASE = pathlib.Path(__file__).resolve().parent


def token_to_item():
    """Map RecBole's score-matrix column ids back to original MovieLens item ids."""
    from recbole.data import create_dataset
    cfg = build_config("ml100k", "SASRec", 1, 1, {}, 2026, max_len=50)
    ds = create_dataset(cfg)
    f2t = ds.field2token_id["item_id"]
    out = {}
    for orig, tok in f2t.items():
        try:
            out[int(tok)] = int(orig)
        except (ValueError, TypeError):
            continue  # [PAD] token
    return out


TOKEN2ITEM = token_to_item()
print("token->item mapping size:", len(TOKEN2ITEM))
SCORES = BASE / "scores"
TMP = BASE / "_ppt_tmp"
TMP.mkdir(exist_ok=True)

# ---- movie metadata ----
titles, genres = {}, {}
for line in (BASE / "data/ml-100k/u.item").open(encoding="latin-1"):
    parts = line.rstrip("\n").split("|")
    if len(parts) < 24:
        continue
    mid = int(parts[0])
    titles[mid] = parts[1]
    genres[mid] = np.array([int(x) for x in parts[5:24]], dtype=np.float64)  # 19 flags
gids = [line.split("|")[0] for line in
        (BASE / "data/ml-100k/u.genre").read_text(encoding="latin-1").splitlines() if line.strip()]
# skip 'unknown' (index 0); keep 18 real genres
genre_names = gids[1:19]


def top10_from_scores(scores, k=10):
    return np.argpartition(-scores, k, axis=1)[:, :k]


CLASSICAL_INDEX2ITEM = {}


def classical_top10(model):
    global CLASSICAL_INDEX2ITEM
    rows = load_ml100k()
    rows = [r for r in rows if r[2] >= 4]
    items = sorted({r[1] for r in rows})
    CLASSICAL_INDEX2ITEM = {k: orig for k, orig in enumerate(items)}
    data, n_users, n_items = build_index(rows)
    train, val, test = temporal_split(data, n_users)
    R = to_sparse(train, n_users, n_items)
    sc = fit_and_score(model, R, n_users, n_items)
    for u in range(n_users):
        sc[u, train[u]] = -np.inf
    return top10_from_scores(sc)


def deep_top10(model):
    z = np.load(SCORES / f"ml100k_{model}_k10.npz")
    return top10_from_scores(z["scores"].astype(np.float64))


def item_genre(idx, model):
    if model in ("SASRec", "BERT4Rec", "LightGCN"):
        orig = TOKEN2ITEM.get(int(idx))
    else:
        orig = CLASSICAL_INDEX2ITEM.get(int(idx))
    return genres.get(orig, np.zeros(19))[1:19]


def ild(top, model):
    """Mean intra-list genre diversity: 1 - cosine similarity, averaged over pairs."""
    vals = []
    for row in top:
        g = np.array([item_genre(i, model) for i in row])
        norms = np.linalg.norm(g, axis=1)
        norms[norms == 0] = 1.0
        gn = g / norms[:, None]
        sim = gn @ gn.T
        iu = np.triu_indices(len(row), k=1)
        vals.append(float(1.0 - sim[iu].mean()))
    return float(np.mean(vals))


def genre_dist(top, model):
    counts = np.zeros(len(genre_names), dtype=np.float64)
    for row in top:
        for item in row:
            counts += item_genre(item, model)
    return counts / max(counts.sum(), 1.0) * 100.0


models = {
    "Popularity": classical_top10(Popularity()),
    "SVD": classical_top10(SVDCF(k=32, seed=0)),
    "SASRec": deep_top10("SASRec"),
    "BERT4Rec": deep_top10("BERT4Rec"),
    "LightGCN": deep_top10("LightGCN"),
}

ild_vals = {m: ild(t, m) for m, t in models.items()}
dist = {m: genre_dist(t, m) for m, t in models.items()}

lines = ["| Model | ILD (higher = more diverse)", "|---|---:|"]
for m, v in ild_vals.items():
    lines.append(f"| {m} | {v:.4f} |")
(BASE / "ild_results.md").write_text("\n".join(lines), encoding="utf-8")

# genre table: top genres averaged across models
top_genres = np.argsort(-np.mean([dist[m] for m in models], axis=0))[:8]
glines = ["| Genre | " + " | ".join(models.keys()) + " |",
          "|---|" + "---:|" * len(models)]
for gi in top_genres:
    row = [genre_names[gi]] + [f"{dist[m][gi]:.1f}" for m in models]
    glines.append("| " + " | ".join(row) + " |")
(BASE / "genre_results.md").write_text("\n".join(glines), encoding="utf-8")

# genre bar chart
x = np.arange(len(top_genres)); w = 0.16
fig, ax = plt.subplots(figsize=(10, 4.2))
for i, m in enumerate(models):
    ax.bar(x + (i - 2) * w, [dist[m][g] for g in top_genres], w, label=m)
ax.set_xticks(x); ax.set_xticklabels([genre_names[g] for g in top_genres], rotation=25, ha="right", fontsize=9)
ax.set_ylabel("% of top-10 slots"); ax.set_title("Genre distribution of top-10 recommendations")
ax.legend(fontsize=8); ax.grid(axis="y", alpha=0.3); fig.tight_layout()
fig.savefig(TMP / "genres.png", dpi=160); plt.close(fig)

json.dump({"ild": ild_vals, "genre_percent": {m: dist[m].tolist() for m in models},
           "genres": genre_names}, open(BASE / "diversity_results.json", "w"), indent=2)
print("\n".join(lines))
print("\n" + "\n".join(glines))

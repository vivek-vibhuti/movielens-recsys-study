"""
Small working recommendation UI (Streamlit) for the B.Tech project demo.

Run:  streamlit run recommendation_app.py
Shows, for a chosen user and model, the top-10 recommended movies with real
titles and the model's measured HR/NDCG/Coverage/AvgPop on the test split.
"""
import pathlib

import numpy as np
import streamlit as st

BASE = pathlib.Path(__file__).resolve().parent
SCORES = BASE / "scores"
DATA = BASE / "data" / "ml-100k"

st.set_page_config(page_title="Movie Recommendation System", layout="wide")
st.title("Personalized Movie Recommendation System")
st.caption("MovieLens-100K · frozen temporal leave-one-out · top-10 recommendations")

# ---- movie titles ----
titles = {}
for line in (DATA / "u.item").open(encoding="latin-1"):
    parts = line.rstrip("\n").split("|")
    if len(parts) >= 2:
        titles[int(parts[0])] = parts[1]

# ---- RecBole token -> original item id ----
@st.cache_resource
def token_map():
    from recbole_tune import build_config
    from recbole.data import create_dataset
    cfg = build_config("ml100k", "SASRec", 1, 1, {}, 2026, max_len=50)
    ds = create_dataset(cfg)
    out = {}
    for orig, tok in ds.field2token_id["item_id"].items():
        try:
            out[int(tok)] = int(orig)
        except (ValueError, TypeError):
            continue
    return out


TOKEN2ITEM = token_map()

MODELS = {
    "SASRec": (0.1316, 0.0579, 0.4814, 135.64),
    "BERT4Rec": (0.1139, 0.0557, 0.3833, 151.00),
    "LightGCN": (0.1001, 0.0491, 0.0767, 291.65),
}

model = st.selectbox("Recommendation model", list(MODELS.keys()))
z = np.load(SCORES / f"ml100k_{model}_k10.npz")
scores, gt = z["scores"], z["gt"]
n_users = scores.shape[0]
user = st.number_input("Select a user (test user index)", min_value=0,
                       max_value=n_users - 1, value=0)

if st.button("Recommend movies"):
    row = scores[user]
    # already masked: padding token 0 and seen items have -inf
    top = np.argpartition(-row, 10)[:10]
    top = top[np.argsort(-row[top])]
    st.subheader("Recommended movies")
    for rank, tok in enumerate(top, 1):
        orig = TOKEN2ITEM.get(int(tok))
        st.write(f"**{rank}.** {titles.get(orig, f'item {orig}')}")

    hr, ndcg, cov, pop = MODELS[model]
    st.subheader("Model performance (test split)")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("HR@10", f"{hr:.4f}")
    c2.metric("NDCG@10", f"{ndcg:.4f}")
    c3.metric("Coverage@10", f"{cov:.4f}")
    c4.metric("Avg popularity@10", f"{pop:.2f}")

    held = TOKEN2ITEM.get(int(gt[user]))
    st.caption(f"Held-out item for this user: {titles.get(held, held)}")

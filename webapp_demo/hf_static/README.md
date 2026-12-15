---
title: MovieLens Recommender Studio
emoji: 🎬
colorFrom: blue
colorTo: indigo
sdk: static
pinned: false
license: mit
short_description: Compare 9 movie recommenders and debias them live
---

# MovieLens Recommender Studio

Interactive demo of nine movie recommenders trained on MovieLens-100K under
one frozen temporal protocol: Popularity, User-KNN, Item-KNN, SVD, Hybrid,
ALS, SASRec, BERT4Rec and LightGCN.

- **By user** - pick a user, see their history and top-10 recommendations.
- **By movie** - pick any of 1,682 movies and get similar-film recommendations.
- **CDR lambda slider** - watch a do-no-harm debiasing re-ranker trade
  popularity bias for catalogue coverage in real time.
- **Story mode** - `/story.html` is a 10-scene animated walkthrough for a layman.

Everything runs in the browser: recommendations are computed from
pre-exported score lists (top-100 candidates per user/model), so no backend
or GPU is needed. CDR re-ranking is applied to those candidates on the fly.

Built from the study in `movielens-recsys-study` (private GitHub repo).

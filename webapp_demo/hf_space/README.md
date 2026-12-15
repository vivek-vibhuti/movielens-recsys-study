---
title: MovieLens Recommender Studio
emoji: 🎬
colorFrom: blue
colorTo: indigo
sdk: docker
app_port: 7860
pinned: false
license: mit
short_description: Compare 9 movie recommenders and debias them live
---

# MovieLens Recommender Studio

Interactive demo of nine movie recommenders trained on MovieLens-100K under one
frozen temporal protocol: Popularity, User-KNN, Item-KNN, SVD, Hybrid, ALS,
SASRec, BERT4Rec and LightGCN.

- **By user:** pick a user, see their history and top-10 recommendations.
- **By movie:** pick any of 1,682 movies and get similar-film recommendations.
- **CDR λ slider:** watch a do-no-harm debiasing re-ranker trade popularity bias
  for catalogue coverage in real time.
- **Story mode:** `/story.html` is a 10-scene animated walkthrough for a layman.

Built with FastAPI + vanilla HTML/CSS/JS. No GPU needed at runtime.

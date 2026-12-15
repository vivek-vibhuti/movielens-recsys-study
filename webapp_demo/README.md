# MovieLens Recommender Web Demo

A working backend + frontend demo of the recommender study.

- **Backend:** FastAPI (`backend/main.py`, `backend/core.py`)
- **Frontend:** plain HTML/CSS/JS (`frontend/`)
- **Data:** MovieLens-100K ratings, titles and cached deep-model scores (`data/`)

## Run locally

```powershell
cd webapp_demo
python -m pip install -r requirements.txt
cd backend
python -m uvicorn main:app --host 127.0.0.1 --port 8000
```

Then open **http://127.0.0.1:8000** for the interactive demo, or
**http://127.0.0.1:8000/story.html** for the animated "movie" walkthrough
(10 auto-playing scenes in layman language, with play/pause and arrow keys).

Startup takes ~20-25 s: the six classical models are trained live in memory
from the ratings, then the three deep score caches are loaded.

## What the demo shows

| Feature | Detail |
|---|---|
| 9 models | Popularity, User-KNN, Item-KNN, SVD, Hybrid, ALS (live) + SASRec, BERT4Rec, LightGCN (cached) |
| **By user** mode | User history (rated movies) + recommendations for the classical models |
| **By movie** mode | Type/search any of the 1,682 movies → similar-film recommendations from item-item cosine similarity, with co-watch counts |
| Deep models | Browsed as anonymous test cases (the RecBole score cache stores no user ids) |
| CDR slider | Lambda 0-1 re-ranks in real time and shows average popularity before/after |
| Reveal | User mode: the movie actually watched next (hit/miss). Movie mode: the most co-watched films |
| Metrics | Model cards show the verified 3-seed HR / NDCG / coverage |

## API

| Endpoint | Purpose |
|---|---|
| `GET /api/meta` | Models with metrics, user list, test-case counts |
| `GET /api/user/{id}` | History for a MovieLens user id |
| `GET /api/recommend?model=&who=&k=&lam=` | Top-k list, optionally CDR-re-ranked |
| `GET /api/movies` | All 1,682 movies (id, title, like count) |
| `GET /api/recommend_movie?movie=&k=&lam=` | Similar movies + co-watch evidence, optionally CDR-re-ranked |

## Data provenance

- `u.data`, `u.item`, `u.genre` - original MovieLens-100K files.
- `ml100k_*_k10.npz` - full-sort scores cached from the trained RecBole models.
- `item_map_shared.json` - item token -> MovieLens id.
- `metrics.json` - built from the verified result files (`tools/build_metrics.py`).

## Deployment

The app is a standard ASGI service with a 1.8 s startup (the heavy matrices are
cached in `data/precomputed.npz`). No GPU or PyTorch is needed at runtime - only
numpy/scipy/fastapi/uvicorn.

**Render (recommended, free tier):**
1. Push this folder to GitHub (already done).
2. On render.com: *New → Blueprint*, pick this repo - `webapp_demo/render.yaml`
   defines everything (root dir, build, start command, health check).
3. The public URL will look like `https://movielens-recsys-demo.onrender.com`.

Manual alternative on Render/Railway:
- Root directory: `webapp_demo`
- Build: `pip install -r requirements.txt`
- Start: `cd backend && uvicorn main:app --host 0.0.0.0 --port $PORT`

**Vercel:** works for the static UI, but a persistent FastAPI server is not
Vercel's native model (needs a serverless adapter), so Render is simpler.

## Rebuilding helper data

```powershell
python tools/build_metrics.py      # metrics.json from result files
python tools/save_item_map.py      # shared item map
```

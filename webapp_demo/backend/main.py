"""FastAPI backend for the MovieLens recommendation demo."""
import pathlib

from fastapi import FastAPI, HTTPException, Query
from fastapi.staticfiles import StaticFiles

from core import Engine

FRONTEND = pathlib.Path(__file__).resolve().parent.parent / "frontend"

app = FastAPI(title="MovieLens Recommender Demo", version="1.0")
engine = Engine()


@app.get("/api/meta")
def meta():
    return engine.meta()


@app.get("/api/user/{user_id}")
def user(user_id: int):
    if user_id not in engine.u2idx:
        raise HTTPException(404, f"user {user_id} is not in the evaluation set")
    return {"user": user_id,
            "history": engine.history(user_id)[:40],
            "actual_next": (engine.movie(engine.test_item[user_id])
                            if user_id in engine.test_item else None)}


@app.get("/api/recommend")
def recommend(model: str, who: int, k: int = Query(10, ge=1, le=50),
              lam: float = Query(0.0, ge=0.0, le=1.0)):
    out = engine.recommend(model, who, k=k, lam=lam)
    if out is None:
        raise HTTPException(404, "unknown model or index out of range")
    return out


@app.get("/api/movies")
def movies():
    return engine.movies()


@app.get("/api/recommend_movie")
def recommend_movie(movie: int, k: int = Query(10, ge=1, le=50),
                    lam: float = Query(0.0, ge=0.0, le=1.0)):
    out = engine.recommend_movie(movie, k=k, lam=lam)
    if out is None:
        raise HTTPException(404, "movie has no interactions in the evaluation set")
    return out


app.mount("/", StaticFiles(directory=str(FRONTEND), html=True), name="frontend")

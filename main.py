from __future__ import annotations

import logging
import time
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Query, Request

from . import service
from .schemas import FeatureImportance, GroupStats, Health, PredictIn, PredictOut

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")


@asynccontextmanager
async def lifespan(app: FastAPI):
    service.load()
    yield


app = FastAPI(
    title="Population Analytics API",
    description="Лабораторная работа № 4: статистика по регионам и прогноз численности населения.",
    version="1.0.0",
    lifespan=lifespan,
)


@app.middleware("http")
async def access_log(request: Request, call_next):
    started = time.perf_counter()
    response = await call_next(request)
    elapsed = (time.perf_counter() - started) * 1000
    logging.getLogger("api.access").info("%s %s -> %s (%.1f ms)", request.method, request.url.path, response.status_code, elapsed)
    return response


@app.get("/health", response_model=Health, tags=["Состояние"])
def health():
    return service.health()


@app.get("/groups/{name}/stats", response_model=GroupStats, tags=["Аналитика"])
def group_stats(name: str):
    if service.STATE.frame is None:
        raise HTTPException(503, "Витрина не загружена, см. README, раздел «Частые ошибки»")
    result = service.group_stats(name)
    if result is None:
        raise HTTPException(404, f"Группа «{name}» не найдена")
    return result


@app.get("/features/top", response_model=list[FeatureImportance], tags=["Аналитика"])
def top_features(limit: int = Query(10, ge=1, le=50)):
    return service.top_features(limit)


@app.post("/predict", response_model=PredictOut, tags=["Модель"])
def predict(item: PredictIn):
    if not service.model_ready():
        raise HTTPException(503, "Модель не загружена, см. README, раздел «Частые ошибки»")
    try:
        return service.predict(item)
    except LookupError as exc:
        raise HTTPException(404, str(exc)) from None
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from None

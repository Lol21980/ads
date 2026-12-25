from __future__ import annotations

import json
import logging
import math
from dataclasses import dataclass

import joblib
import numpy as np
import pandas as pd

from .config import get_settings
from .schemas import FeatureImportance, GroupStats, PredictIn, PredictOut

logger = logging.getLogger(__name__)


@dataclass
class State:
    frame: pd.DataFrame | None = None
    model: object | None = None
    importance: list[dict] | None = None
    model_version: str = "unknown"
    error: str | None = None


STATE = State()


def reset() -> None:
    global STATE
    STATE = State()


def load() -> None:
    """Load the showcase, model and feature importance once at application start."""
    reset()
    settings = get_settings()
    STATE.model_version = settings.model_version
    errors: list[str] = []
    try:
        STATE.frame = pd.read_parquet(settings.features_path)
    except Exception as exc:  # startup must stay alive and explain the problem via /health
        errors.append(f"витрина: {exc}")
        logger.exception("Could not load feature store")
    try:
        STATE.model = joblib.load(settings.model_path)
    except Exception as exc:
        errors.append(f"модель: {exc}")
        logger.exception("Could not load model")
    try:
        data = json.loads(settings.importance_path.read_text(encoding="utf-8"))
        STATE.importance = [dict(item) for item in data]
    except Exception as exc:
        errors.append(f"важность: {exc}")
        STATE.importance = []
        logger.exception("Could not load importance")
    STATE.error = "; ".join(errors) or None


def model_ready() -> bool:
    return STATE.model is not None and STATE.frame is not None


def health() -> dict:
    return {
        "status": "ok" if model_ready() else "degraded",
        "model_loaded": model_ready(),
        "rows": 0 if STATE.frame is None else len(STATE.frame),
        "model_version": STATE.model_version,
        "error": STATE.error,
    }


def group_stats(name: str) -> GroupStats | None:
    if STATE.frame is None:
        return None
    key = name.strip().casefold()
    values = STATE.frame[STATE.frame["region"].astype(str).str.casefold() == key]
    if values.empty:
        return None
    target = pd.to_numeric(values["target_value"], errors="coerce")
    return GroupStats(
        name=str(values["region"].iloc[0]),
        records=len(values),
        target_median=float(target.median()),
        target_mean=float(target.mean()),
        missing_share=float(target.isna().mean()),
    )


def top_features(limit: int) -> list[FeatureImportance]:
    rows = (STATE.importance or [])[:limit]
    return [FeatureImportance(feature=str(x["feature"]), importance=float(x["importance"])) for x in rows]


def _lookup_defaults(item: PredictIn) -> dict:
    if STATE.frame is None:
        raise RuntimeError("Витрина не загружена")
    frame = STATE.frame
    country = frame[frame["country_code"].astype(str).str.upper() == item.country_code]
    region = frame[frame["region"].astype(str).str.casefold() == item.region.casefold()]
    if country.empty:
        raise ValueError(f"Код страны {item.country_code} отсутствует в витрине")
    if region.empty:
        raise LookupError(f"Группа {item.region} отсутствует в витрине")
    row = country.iloc[0]
    return {
        "country_freq": float(row["country_freq"]),
        "region_freq": float(region.iloc[0]["region_freq"]),
        "country_records": int(row["country_records"]),
        "country_first_year": int(row["country_first_year"]),
        "country_last_year": int(row["country_last_year"]),
        "country_span": int(row["country_span"]),
        "region_records": int(region.iloc[0]["region_records"]),
    }


def _feature_row(item: PredictIn) -> pd.DataFrame:
    base = _lookup_defaults(item)
    text = f"{item.country_name} {item.description}".lower()
    year = item.year
    first = base["country_first_year"]
    last = base["country_last_year"]
    span = max(last - first, 1)
    features = {
        "year": year,
        "year_since_1960": year - 1960,
        "decade_number": (year // 10) * 10,
        "year_sin_10": math.sin(2 * math.pi * (year % 10) / 10),
        "year_cos_10": math.cos(2 * math.pi * (year % 10) / 10),
        "after_1990": int(year >= 1990),
        "after_2000": int(year >= 2000),
        "after_2020": int(year >= 2020),
        **base,
        "country_progress": float(np.clip((year - first) / span, 0, 1)),
        "text_len": len(text),
        "word_count": len(text.split()),
        "digit_count": sum(ch.isdigit() for ch in text),
        "parenthesis_count": text.count("(") + text.count(")"),
        "has_united": int("united" in text),
        "has_island": int("island" in text),
        "has_republic": int("republic" in text),
        "has_america": int("america" in text),
        "has_africa": int("africa" in text),
        "has_asia": int("asia" in text),
        "country_code": item.country_code,
        "region": item.region,
        "decade": f"{(year // 10) * 10}s",
    }
    return pd.DataFrame([features])


def predict(item: PredictIn) -> PredictOut:
    if not model_ready():
        raise RuntimeError("Модель или витрина не загружены")
    value = max(0.0, float(STATE.model.predict(_feature_row(item))[0]))
    return PredictOut(prediction=value, unit="человек", model_version=STATE.model_version)

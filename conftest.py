from __future__ import annotations

import json

import joblib
import pandas as pd
import pytest

from src.api.tiny_model import TinyModel


@pytest.fixture
def api_env(tmp_path, monkeypatch):
    rows = []
    for code, region, base in [("SWE", "Europe & Central Asia", 9_000_000), ("BRA", "Latin America & Caribbean", 150_000_000)]:
        for year in range(2000, 2030):
            rows.append({
                "country_code": code, "region": region, "target_value": base + (year - 2000) * 100_000,
                "country_freq": 0.5, "region_freq": 0.5, "country_records": 30,
                "country_first_year": 2000, "country_last_year": 2029, "country_span": 30,
                "region_records": 30,
            })
    frame_path = tmp_path / "features.parquet"
    model_path = tmp_path / "model.joblib"
    importance_path = tmp_path / "importance.json"
    pd.DataFrame(rows).to_parquet(frame_path, index=False)
    joblib.dump(TinyModel(), model_path)
    importance_path.write_text(json.dumps([
        {"feature": "country_code", "importance": 10.0},
        {"feature": "year", "importance": 5.0},
        {"feature": "region", "importance": 2.0},
    ]), encoding="utf-8")
    monkeypatch.setenv("FEATURES_PATH", str(frame_path))
    monkeypatch.setenv("MODEL_PATH", str(model_path))
    monkeypatch.setenv("IMPORTANCE_PATH", str(importance_path))
    monkeypatch.setenv("MODEL_VERSION", "test-model")
    return tmp_path

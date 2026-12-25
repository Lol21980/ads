from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


@dataclass(frozen=True)
class Settings:
    features_path: Path
    model_path: Path
    importance_path: Path
    model_version: str


def get_settings() -> Settings:
    """Read paths at load time so tests can override them safely."""
    return Settings(
        features_path=Path(os.getenv("FEATURES_PATH", ROOT / "data/processed/features.parquet")),
        model_path=Path(os.getenv("MODEL_PATH", ROOT / "models/regressor.joblib")),
        importance_path=Path(os.getenv("IMPORTANCE_PATH", ROOT / "models/importance.json")),
        model_version=os.getenv("MODEL_VERSION", "lr3-random-forest-regressor-v1"),
    )

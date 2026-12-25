from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field, field_validator


class Health(BaseModel):
    status: str
    model_loaded: bool
    rows: int
    model_version: str
    error: str | None = None


class GroupStats(BaseModel):
    name: str
    records: int
    target_median: float
    target_mean: float
    missing_share: float


class FeatureImportance(BaseModel):
    feature: str
    importance: float


class PredictIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    country_code: str = Field(min_length=3, max_length=3, pattern=r"^[A-Za-z]{3}$")
    region: str = Field(min_length=2, max_length=100)
    year: int = Field(ge=1960, le=2035)
    country_name: str = Field(min_length=2, max_length=120)
    description: str = Field(min_length=1, max_length=500)

    @field_validator("country_code")
    @classmethod
    def normalize_code(cls, value: str) -> str:
        return value.upper()

    @field_validator("region", "country_name", "description")
    @classmethod
    def strip_text(cls, value: str) -> str:
        return value.strip()


class PredictOut(BaseModel):
    prediction: float
    unit: str
    model_version: str

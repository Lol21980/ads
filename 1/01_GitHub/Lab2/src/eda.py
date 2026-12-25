from __future__ import annotations
import statistics
import time
import numpy as np
import pandas as pd

TARGET = "SP.POP.TOTL"

def target_frame(clean: pd.DataFrame) -> pd.DataFrame:
    frame = clean.loc[clean["indicator_code"].eq(TARGET) & clean["income_group"].notna()].copy()
    return frame.drop_duplicates(["country_code", "year"])

def target_summary(frame: pd.DataFrame) -> pd.Series:
    s = frame["value"]
    return pd.Series({"count": s.count(), "missing": s.isna().sum(), "min": s.min(),
        "q1": s.quantile(.25), "median": s.median(), "mean": s.mean(),
        "q3": s.quantile(.75), "max": s.max(), "skew": s.skew()})

def period_series(frame: pd.DataFrame) -> pd.DataFrame:
    out = frame.groupby("year", observed=True)["value"].agg(count="count", median="median", mean="mean")
    calendar = pd.Index(range(int(frame.year.min()), int(frame.year.max()) + 1), name="year")
    out = out.reindex(calendar)
    out["count"] = out["count"].fillna(0).astype(int)
    return out.reset_index()

def group_aggregates(frame: pd.DataFrame) -> pd.DataFrame:
    out = frame.groupby("income_group", observed=True)["value"].agg(count="count", median="median", mean="mean")
    out["missing_share"] = frame.groupby("income_group", observed=True)["value"].apply(lambda s: s.isna().mean())
    return out.sort_values("median", ascending=False)

def anomaly_masks(frame: pd.DataFrame):
    s = frame["value"]
    q1, q3 = s.quantile([.25, .75]); iqr = q3 - q1
    iqr_mask = (s < q1 - 1.5 * iqr) | (s > q3 + 1.5 * iqr)
    z_mask = ((s - s.mean()) / s.std(ddof=0)).abs() > 3
    return iqr_mask, z_mask

def mean_loop(values):
    total = 0.0; count = 0
    for value in values:
        if value == value:
            total += float(value); count += 1
    return total / count

def mean_numpy(values):
    return float(np.nanmean(np.asarray(values, dtype="float64")))

def median_seconds(func, values, repeats=3):
    func(values)
    marks = []
    for _ in range(repeats):
        start = time.perf_counter(); func(values); marks.append(time.perf_counter() - start)
    return statistics.median(marks)

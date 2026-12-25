from __future__ import annotations
import pandas as pd
from .config import PANDAS_DTYPES


def _log(step, before, after, changed=0, note=""):
    return {
        "step": step,
        "processed": before,
        "changed": int(changed),
        "removed": int(before - after),
        "rows_after": after,
        "note": note,
    }


def normalize_text(df):
    before = len(df)
    changed = 0
    text_cols = df.select_dtypes(include=["object", "string"]).columns
    for col in text_cols:
        old = df[col].astype("string")
        new = (
            old.str.replace(r"<[^>]+>", " ", regex=True)
            .str.replace(r"\s+", " ", regex=True)
            .str.strip()
        )
        changed += int((old.fillna("") != new.fillna("")).sum())
        df[col] = new.replace({"": pd.NA, "n/a": pd.NA, "none": pd.NA, "null": pd.NA})
    return df, _log("Нормализация текста и скрытых пропусков", before, len(df), changed)


def assign_types(df):
    before = len(df)
    changed = 0
    df["year"] = pd.to_numeric(df["year"], errors="coerce").astype("Int16")
    df["value"] = pd.to_numeric(df["value"], errors="coerce").astype("Float64")
    for col, dtype in PANDAS_DTYPES.items():
        if col in df and col not in ("year", "value"):
            try:
                df[col] = df[col].astype(dtype)
            except (TypeError, ValueError):
                pass
    return df, _log("Явное назначение типов", before, len(df), changed)


def remove_duplicates(df):
    before = len(df)
    df = df.drop_duplicates()
    log1 = _log("Удаление полных дубликатов", before, len(df))
    before2 = len(df)
    key = ["dataset_id", "country_code", "indicator_code", "year"]
    df = df.drop_duplicates(key, keep="last")
    log2 = _log("Удаление дубликатов составного ключа", before2, len(df))
    return df, [log1, log2]


def add_quality_flags(df):
    before = len(df)
    df["year_invalid"] = df["year"].isna() | (df["year"] < 1960) | (df["year"] > 2026)
    df["value_missing"] = df["value"].isna()
    df["service_fields_missing"] = df[["region", "income_group"]].isna().any(axis=1)
    return df, _log(
        "Предметные проверки и флаги качества",
        before,
        len(df),
        int(
            df[["year_invalid", "value_missing", "service_fields_missing"]]
            .any(axis=1)
            .sum()
        ),
    )


def add_outlier_flags(df):
    before = len(df)
    df["outlier_iqr"] = False
    df["outlier_mad"] = False
    # Выбросы сравниваются только внутри одного показателя.
    for _, idx in df.groupby("indicator_code", observed=True).groups.items():
        s = df.loc[idx, "value"].dropna()
        if len(s) < 8:
            continue
        q1, q3 = s.quantile([0.25, 0.75])
        iqr = q3 - q1
        if iqr > 0:
            df.loc[s.index, "outlier_iqr"] = (s < q1 - 1.5 * iqr) | (s > q3 + 1.5 * iqr)
        med = s.median()
        mad = (s - med).abs().median()
        if mad > 0:
            df.loc[s.index, "outlier_mad"] = (0.6745 * (s - med).abs() / mad) > 3.5
    changed = int((df["outlier_iqr"] | df["outlier_mad"]).sum())
    return df, _log(
        "Выявление выбросов IQR и MAD",
        before,
        len(df),
        changed,
        "Строки помечены, но не удалены",
    )


def clean_all(source: pd.DataFrame):
    df = source.copy()
    logs = []
    df, log = normalize_text(df)
    logs.append(log)
    df, log = assign_types(df)
    logs.append(log)
    df, duplogs = remove_duplicates(df)
    logs.extend(duplogs)
    df, log = add_quality_flags(df)
    logs.append(log)
    df, log = add_outlier_flags(df)
    logs.append(log)
    return df, pd.DataFrame(logs)

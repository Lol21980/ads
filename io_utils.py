from __future__ import annotations
from pathlib import Path
import pandas as pd
from .config import DATASET_PATTERNS, RAW, RENAME, SOURCE_COLUMNS


def discover_inputs(raw_dir: Path = RAW) -> list[Path]:
    found = []
    for pattern in DATASET_PATTERNS:
        matches = sorted(raw_dir.glob(pattern))
        if not matches:
            raise FileNotFoundError(f"Не найден файл {pattern} в {raw_dir}")
        found.append(matches[0])
    return found


def inspect_file(path: Path, nrows: int = 100) -> dict:
    sample = pd.read_csv(path, sep=";", encoding="utf-8-sig", nrows=nrows)
    return {
        "path": str(path),
        "bytes": path.stat().st_size,
        "columns": sample.columns.tolist(),
        "sample_rows": len(sample),
    }


def make_debug_slice(paths: list[Path], output: Path, total_rows: int = 200_000):
    per_file = total_rows // len(paths)
    frames = []
    for dataset_id, path in enumerate(paths, 1):
        frame = pd.read_csv(
            path,
            sep=";",
            encoding="utf-8-sig",
            nrows=per_file,
            low_memory=False,
        )
        frame["dataset_id"] = dataset_id
        frames.append(frame)
    result = pd.concat(frames, ignore_index=True)
    output.parent.mkdir(parents=True, exist_ok=True)
    result.to_csv(output, index=False, encoding="utf-8-sig")
    return result


def read_sources(paths: list[Path], limit_per_file: int | None = None) -> pd.DataFrame:
    frames = []
    for dataset_id, path in enumerate(paths, 1):
        df = pd.read_csv(
            path,
            sep=";",
            encoding="utf-8-sig",
            nrows=limit_per_file,
            low_memory=False,
            na_values=["", "..", "—", "нет данных"],
        )
        if df.columns.tolist() != SOURCE_COLUMNS:
            raise ValueError(f"Неожиданная схема {path.name}: {df.columns.tolist()}")
        df = df.rename(columns=RENAME)
        # The source files contain mixed empty/string/numeric values.  Normalize
        # the two numeric columns before the intermediate Parquet is written;
        # otherwise pyarrow fails on an object column containing both strings
        # and floats.
        df["year"] = pd.to_numeric(df["year"], errors="coerce").astype("Int16")
        df["value"] = pd.to_numeric(df["value"], errors="coerce").astype("Float64")
        for column in df.columns.difference(["year", "value"]):
            df[column] = df[column].astype("string")
        df["dataset_id"] = dataset_id
        frames.append(df)
    return pd.concat(frames, ignore_index=True)

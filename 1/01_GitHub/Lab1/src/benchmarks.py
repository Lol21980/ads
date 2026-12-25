from __future__ import annotations
import gc
import statistics
import time
from pathlib import Path
import pandas as pd
from .config import INTERIM, PROCESSED


def median(fn, repeats=3):
    fn()
    values = []
    for _ in range(repeats):
        gc.collect()
        t = time.perf_counter()
        fn()
        values.append(time.perf_counter() - t)
    return statistics.median(values)


def formats(source=INTERIM / "source_full.parquet"):
    df = pd.read_parquet(source)
    INTERIM.mkdir(parents=True, exist_ok=True)
    rows = []
    specs = [
        (
            "CSV",
            INTERIM / "bench.csv",
            lambda p: df.to_csv(p, index=False),
            lambda p: pd.read_csv(p, low_memory=False),
        ),
        (
            "Pickle",
            INTERIM / "bench.pkl",
            lambda p: df.to_pickle(p),
            lambda p: pd.read_pickle(p),
        ),
        (
            "Feather",
            INTERIM / "bench.feather",
            lambda p: df.to_feather(p),
            lambda p: pd.read_feather(p),
        ),
        (
            "Parquet (snappy)",
            INTERIM / "bench.parquet",
            lambda p: df.to_parquet(p, compression="snappy", index=False),
            lambda p: pd.read_parquet(p),
        ),
    ]
    for name, path, write, read in specs:
        wt = median(lambda: write(path))
        rt = median(lambda: read(path))
        rows.append([name, path.stat().st_size / 1e6, wt, rt])
    pq = INTERIM / "bench.parquet"
    cols = ["country_code", "indicator_code", "value"]
    rows.append(
        [
            "Parquet, 3 столбца",
            pq.stat().st_size / 1e6,
            None,
            median(lambda: pd.read_parquet(pq, columns=cols)),
        ]
    )
    out = pd.DataFrame(rows, columns=["format", "size_mb", "write_s", "read_s"])
    out.to_csv(PROCESSED / "format_benchmark.csv", index=False)
    return out


def optimize(source=INTERIM / "source_full.parquet"):
    df = pd.read_parquet(source)
    before_mem = df.memory_usage(deep=True).sum() / 1e6
    before_group = median(lambda: df.groupby("indicator_topic", dropna=False).size())
    typed = df.copy()
    for c in ["region", "income_group", "indicator_topic"]:
        typed[c] = typed[c].astype("category")
    typed["year"] = typed["year"].astype("Int16")
    typed["dataset_id"] = typed["dataset_id"].astype("Int8")
    path = INTERIM / "source_typed.parquet"
    typed.to_parquet(path, compression="snappy", index=False)
    result = pd.DataFrame(
        [
            {
                "memory_before_mb": before_mem,
                "memory_after_mb": typed.memory_usage(deep=True).sum() / 1e6,
                "file_before_mb": Path(source).stat().st_size / 1e6,
                "file_after_mb": path.stat().st_size / 1e6,
                "group_before_s": before_group,
                "group_after_s": median(
                    lambda: typed.groupby(
                        "indicator_topic", observed=True, dropna=False
                    ).size()
                ),
                "category_count": 3,
            }
        ]
    )
    result.to_csv(PROCESSED / "optimization_benchmark.csv", index=False)
    return result


def libraries(source=INTERIM / "source_typed.parquet"):
    import polars as pl

    pd_df = pd.read_parquet(source)
    pl_df = pl.read_parquet(source)
    lookup = pd_df[["country_code", "country_name"]].drop_duplicates()
    ops = {
        "read": (lambda: pd.read_parquet(source), lambda: pl.read_parquet(source)),
        "filter": (
            lambda: pd_df[pd_df.value.notna()],
            lambda: pl_df.filter(pl.col("value").is_not_null()),
        ),
        "group_median": (
            lambda: pd_df.groupby("indicator_topic", observed=True).value.median(),
            lambda: pl_df.group_by("indicator_topic").agg(pl.col("value").median()),
        ),
        "sort": (lambda: pd_df.sort_values("year"), lambda: pl_df.sort("year")),
        "join": (
            lambda: pd_df.merge(
                lookup, on=["country_code", "country_name"], how="left"
            ),
            lambda: pl_df.join(
                pl.from_pandas(lookup), on=["country_code", "country_name"], how="left"
            ),
        ),
        "lazy_chain": (
            lambda: pd_df[pd_df.value.notna()]
            .groupby("indicator_topic", observed=True)
            .value.median()
            .sort_values(),
            lambda: pl.scan_parquet(source)
            .filter(pl.col("value").is_not_null())
            .group_by("indicator_topic")
            .agg(pl.col("value").median())
            .sort("value")
            .collect(),
        ),
    }
    rows = []
    for name, (pf, lf) in ops.items():
        pt = median(pf)
        lt = median(lf)
        rows.append([name, pt, lt, pt / lt if lt else None])
    out = pd.DataFrame(rows, columns=["operation", "pandas_s", "polars_s", "speedup"])
    out.to_csv(PROCESSED / "library_benchmark.csv", index=False)
    return out


def all_benchmarks():
    PROCESSED.mkdir(parents=True, exist_ok=True)
    print(formats())
    print(optimize())
    print(libraries())


if __name__ == "__main__":
    all_benchmarks()

from __future__ import annotations
import os
import sqlite3
import time
from pathlib import Path
import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine
from .config import PROCESSED, ROOT


def normalized_frames(df):
    countries = df[
        ["country_code", "country_name", "region", "income_group"]
    ].drop_duplicates("country_code")
    indicators = df[
        ["indicator_code", "indicator_name", "indicator_topic", "indicator_definition"]
    ].drop_duplicates("indicator_code")
    datasets = pd.DataFrame(
        {
            "dataset_id": [1, 2, 3],
            "dataset_name": [
                "Население, возраст и пол",
                "Рождаемость, смертность, урбанизация",
                "Миграция, фертильность, брачность",
            ],
        }
    )
    observations = df[
        ["dataset_id", "country_code", "indicator_code", "year", "value", "footnote"]
    ].copy()
    return datasets, countries, indicators, observations


def load_sqlite(
    parquet=PROCESSED / "clean.parquet", db=PROCESSED / "demography.sqlite"
):
    df = pd.read_parquet(parquet)
    tables = normalized_frames(df)
    ddl = (ROOT / "sql/schema_sqlite.sql").read_text(encoding="utf-8")
    if Path(db).exists():
        Path(db).unlink()
    started = time.perf_counter()
    with sqlite3.connect(db) as con:
        con.executescript(ddl)
        for name, frame in zip(
            ["datasets", "countries", "indicators", "observations"], tables
        ):
            frame.to_sql(name, con, if_exists="append", index=False, chunksize=10_000)
        con.execute("ANALYZE")
    return time.perf_counter() - started


def sqlite_checks(db=PROCESSED / "demography.sqlite"):
    queries = {
        "count": "SELECT COUNT(*) FROM observations",
        "aggregate": "SELECT dataset_id,COUNT(*),AVG(value) FROM observations GROUP BY dataset_id",
        "range": "SELECT COUNT(*) FROM observations WHERE year BETWEEN 2000 AND 2020",
    }
    rows = []
    with sqlite3.connect(db) as con:
        for name, sql in queries.items():
            times = []
            result = None
            for _ in range(3):
                t = time.perf_counter()
                result = con.execute(sql).fetchall()
                times.append(time.perf_counter() - t)
            rows.append([name, sorted(times)[1], str(result[:5])])
    out = pd.DataFrame(rows, columns=["query", "median_s", "result"])
    out.to_csv(PROCESSED / "sqlite_queries.csv", index=False)
    return out


def load_postgres(parquet=PROCESSED / "clean.parquet"):
    load_dotenv()
    url = f"postgresql+psycopg://{os.environ['POSTGRES_USER']}:{os.environ['POSTGRES_PASSWORD']}@{os.getenv('POSTGRES_HOST','localhost')}:{os.getenv('POSTGRES_PORT','5432')}/{os.environ['POSTGRES_DB']}"
    engine = create_engine(url)
    df = pd.read_parquet(parquet)
    tables = normalized_frames(df)
    ddl = (ROOT / "sql/schema_postgres.sql").read_text(encoding="utf-8")
    with engine.begin() as con:
        for stmt in ddl.split(";"):
            if stmt.strip():
                con.exec_driver_sql(stmt)
    started = time.perf_counter()
    for name, frame in zip(
        ["datasets", "countries", "indicators", "observations"], tables
    ):
        frame.to_sql(
            name,
            engine,
            if_exists="append",
            index=False,
            chunksize=10_000,
            method="multi",
        )
    return time.perf_counter() - started


if __name__ == "__main__":
    import argparse

    ap = argparse.ArgumentParser()
    ap.add_argument("target", choices=["sqlite", "postgres"])
    a = ap.parse_args()
    print(load_sqlite()) if a.target == "sqlite" else print(load_postgres())

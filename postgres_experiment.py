from __future__ import annotations

import csv
import io
import os
import statistics
import time

import pandas as pd
import psycopg
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

from src.config import PROCESSED, ROOT
from src.db import normalized_frames


load_dotenv()

PG = {
    "host": os.getenv("POSTGRES_HOST", "localhost"),
    "port": int(os.getenv("POSTGRES_PORT", "5432")),
    "dbname": os.environ["POSTGRES_DB"],
    "user": os.environ["POSTGRES_USER"],
    "password": os.environ["POSTGRES_PASSWORD"],
}

URL = (
    f"postgresql+psycopg://{PG['user']}:{PG['password']}@"
    f"{PG['host']}:{PG['port']}/{PG['dbname']}"
)


def median_time(function, repeats=3):
    values = []
    result = None
    for _ in range(repeats):
        started = time.perf_counter()
        result = function()
        values.append(time.perf_counter() - started)
    return statistics.median(values), result


def create_schema(engine):
    ddl = (ROOT / "sql" / "schema_postgres.sql").read_text(encoding="utf-8")
    with engine.begin() as connection:
        for statement in ddl.split(";"):
            if statement.strip():
                connection.exec_driver_sql(statement)


def insert_load(engine, tables):
    started = time.perf_counter()
    for name, frame in tables.items():
        frame.to_sql(
            name,
            engine,
            if_exists="append",
            index=False,
            chunksize=10_000,
            method="multi",
        )
    return time.perf_counter() - started


def copy_frame(connection, table_name, frame, chunk_size=100_000):
    columns = list(frame.columns)
    sql = (
        f"COPY {table_name} ({','.join(columns)}) FROM STDIN WITH (FORMAT CSV, NULL '')"
    )
    for start in range(0, len(frame), chunk_size):
        part = frame.iloc[start : start + chunk_size]
        buffer = io.StringIO()
        part.to_csv(
            buffer, index=False, header=False, na_rep="", quoting=csv.QUOTE_MINIMAL
        )
        buffer.seek(0)
        with connection.cursor().copy(sql) as copy:
            while data := buffer.read(1024 * 1024):
                copy.write(data)


def copy_load(tables):
    started = time.perf_counter()
    with psycopg.connect(**PG) as connection:
        for name, frame in tables.items():
            copy_frame(connection, name, frame)
        connection.commit()
    return time.perf_counter() - started


QUERIES = {
    "count": "SELECT COUNT(*) FROM observations",
    "aggregate": "SELECT dataset_id, COUNT(*), AVG(value) FROM observations GROUP BY dataset_id ORDER BY dataset_id",
    "range_without_index": "SELECT COUNT(*) FROM observations WHERE year BETWEEN 2000 AND 2020",
}


def query_results(engine, method):
    rows = []
    with engine.connect() as connection:
        for name, sql in QUERIES.items():
            elapsed, result = median_time(
                lambda: connection.execute(text(sql)).fetchall()
            )
            rows.append(
                {
                    "database": "PostgreSQL",
                    "load_method": method,
                    "operation": name,
                    "median_seconds": elapsed,
                    "result": str(result),
                }
            )
    return rows


def main():
    source = pd.read_parquet(PROCESSED / "clean.parquet")
    datasets, countries, indicators, observations = normalized_frames(source)
    tables = {
        "datasets": datasets,
        "countries": countries,
        "indicators": indicators,
        "observations": observations,
    }
    engine = create_engine(URL)
    results = []

    create_schema(engine)
    insert_seconds = insert_load(engine, tables)
    results.append(
        {
            "database": "PostgreSQL",
            "load_method": "INSERT",
            "operation": "full_load",
            "median_seconds": insert_seconds,
            "result": f"{len(observations)} rows",
        }
    )
    results.extend(query_results(engine, "INSERT"))

    create_schema(engine)
    copy_seconds = copy_load(tables)
    results.append(
        {
            "database": "PostgreSQL",
            "load_method": "COPY",
            "operation": "full_load",
            "median_seconds": copy_seconds,
            "result": f"{len(observations)} rows",
        }
    )
    results.extend(query_results(engine, "COPY"))

    with engine.connect() as connection:
        size = connection.execute(
            text("SELECT pg_database_size(current_database())")
        ).scalar_one()
    results.append(
        {
            "database": "PostgreSQL",
            "load_method": "COPY",
            "operation": "database_size_mb",
            "median_seconds": None,
            "result": size / 1_000_000,
        }
    )

    output = pd.DataFrame(results)
    output.to_csv(PROCESSED / "postgres_results.csv", index=False, encoding="utf-8-sig")

    sqlite_path = PROCESSED / "sqlite_queries.csv"
    if sqlite_path.exists():
        sqlite = pd.read_csv(sqlite_path)
        sqlite_comparison = sqlite.rename(
            columns={"query": "operation", "median_s": "median_seconds"}
        )
        sqlite_comparison.insert(0, "database", "SQLite")
        sqlite_comparison.insert(1, "load_method", "INSERT")
        common = ["database", "load_method", "operation", "median_seconds", "result"]
        comparison = pd.concat(
            [sqlite_comparison[common], output[common]], ignore_index=True
        )
        comparison.to_csv(
            PROCESSED / "database_comparison.csv",
            index=False,
            encoding="utf-8-sig",
        )
    print(output.to_string(index=False))
    print("Сохранено:", PROCESSED / "postgres_results.csv")


if __name__ == "__main__":
    main()

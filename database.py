"""Normalized SQLite representation of the analytical population series."""
import sqlite3
from contextlib import closing
from .analysis import ROOT, load_data

SCHEMA = """
PRAGMA foreign_keys=ON;
CREATE TABLE datasets(dataset_id INTEGER PRIMARY KEY, name TEXT NOT NULL);
CREATE TABLE countries(country_code TEXT PRIMARY KEY, name TEXT NOT NULL,
 region TEXT NOT NULL, income_group TEXT NOT NULL);
CREATE TABLE indicators(indicator_code TEXT PRIMARY KEY, name TEXT NOT NULL);
CREATE TABLE observations(dataset_id INTEGER NOT NULL REFERENCES datasets,
 country_code TEXT NOT NULL REFERENCES countries,
 indicator_code TEXT NOT NULL REFERENCES indicators,
 year INTEGER NOT NULL, value REAL NOT NULL CHECK(value>0),
 PRIMARY KEY(dataset_id,country_code,indicator_code,year));
CREATE INDEX observations_year ON observations(year);
"""

def build(path):
    df = load_data()
    # Refuse to overwrite an existing database.
    from pathlib import Path
    path = Path(path)
    if path.exists():
        raise FileExistsError(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(path)) as con, con:
        con.executescript(SCHEMA)
        con.execute("INSERT INTO datasets VALUES (1, ?)", ("Population snapshot",))
        con.execute("INSERT INTO indicators VALUES (?, ?)", ("SP.POP.TOTL", "Population, total"))
        countries = df[["country_code","country_name","region","income_group"]].drop_duplicates("country_code")
        con.executemany("INSERT INTO countries VALUES (?,?,?,?)", countries.itertuples(index=False,name=None))
        con.executemany("INSERT INTO observations VALUES (1,?,?,?,?)",
                        ((r.country_code,"SP.POP.TOTL",int(r.year),float(r.value)) for r in df.itertuples()))
        assert con.execute("SELECT COUNT(*) FROM observations").fetchone()[0] == len(df)

if __name__ == "__main__":
    build(ROOT/"results/population.sqlite")

"""Extract the analytical series from the supplied semicolon-delimited CSV."""
import argparse
from pathlib import Path
import pandas as pd
from .analysis import DATA

def prepare(source, destination=DATA):
    columns = ["Страна", "Код страны", "Регион", "Группа дохода", "Код показателя",
               "Название показателя", "Год", "Значение"]
    parts = []
    for chunk in pd.read_csv(source, sep=";", encoding="utf-8-sig", usecols=columns,
                             chunksize=100000, low_memory=False):
        selected = chunk[(chunk["Код показателя"] == "SP.POP.TOTL") &
                         chunk["Регион"].notna() & chunk["Группа дохода"].notna()].copy()
        parts.append(selected)
    df = pd.concat(parts, ignore_index=True).rename(columns=dict(zip(columns, [
        "country_name", "country_code", "region", "income_group", "indicator_code",
        "indicator_name", "year", "value"])))
    df["year"] = pd.to_numeric(df.year, errors="raise").astype(int)
    df["value"] = pd.to_numeric(df.value, errors="raise")
    df["decade"] = (df.year//10*10).astype(str)+"s"
    df = df.sort_values(["country_code", "year"])
    if df.duplicated(["country_code", "year"]).any() or (df.value <= 0).any():
        raise ValueError("Invalid source keys or values")
    Path(destination).parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(destination, index=False)
    return df

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("source")
    p.add_argument("--output", default=str(DATA))
    args = p.parse_args()
    print("Rows:", len(prepare(args.source, args.output)))

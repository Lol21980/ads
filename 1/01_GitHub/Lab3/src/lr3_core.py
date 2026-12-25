from __future__ import annotations
from pathlib import Path
import re
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/"data"/"processed"/"population_clean_subset.csv"

def load_data():
    df=pd.read_csv(DATA)
    df["year"]=pd.to_numeric(df["year"],errors="coerce").astype(int)
    df["value"]=pd.to_numeric(df["value"],errors="coerce")
    return df.dropna(subset=["value","income_group","region"]).reset_index(drop=True)

def build_features(df):
    f=pd.DataFrame(index=df.index)
    f["record_id"]=df.country_code.astype(str)+"_"+df.year.astype(str)
    f["target_value"]=df.value.astype(float); f["target_income"]=df.income_group.astype(str)
    f["country_code"]=df.country_code.astype(str); f["region"]=df.region.astype(str); f["decade"]=df.decade.astype(str)
    f["year"]=df.year; f["year_since_1960"]=df.year-1960; f["decade_number"]=(df.year//10)*10
    f["year_sin_10"]=np.sin(2*np.pi*(df.year-1960)/10); f["year_cos_10"]=np.cos(2*np.pi*(df.year-1960)/10)
    for y in (1990,2000,2020): f[f"after_{y}"]=(df.year>=y).astype(int)
    n=len(df)
    for col,name in [("country_code","country_freq"),("region","region_freq"),("income_group","income_freq")]: f[name]=df[col].map(df[col].value_counts()/n)
    g=df.groupby("country_code").year.agg(["count","min","max"])
    f["country_records"]=df.country_code.map(g["count"]); f["country_first_year"]=df.country_code.map(g["min"]); f["country_last_year"]=df.country_code.map(g["max"])
    f["country_span"]=f.country_last_year-f.country_first_year+1; f["country_progress"]=(f.year-f.country_first_year)/f.country_span
    f["region_records"]=df.region.map(df.region.value_counts()); f["income_records"]=df.income_group.map(df.income_group.value_counts())
    text=(df.country_name.fillna("")+" "+df.region.fillna("")+" "+df.income_group.fillna("")).str.lower()
    f["text_len"]=text.str.len(); f["word_count"]=text.str.findall(r"[a-z]+").str.len(); f["digit_count"]=text.str.count(r"\d"); f["parenthesis_count"]=text.str.count(r"[()]")
    for word in ("united","island","republic","america","africa","asia"): f[f"has_{word}"]=text.str.contains(fr"\b{word}s?\b",regex=True).astype(int)
    return f

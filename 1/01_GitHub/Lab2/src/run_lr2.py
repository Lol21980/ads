from __future__ import annotations

import json
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from .eda import anomaly_masks, group_aggregates, mean_loop, mean_numpy, median_seconds, period_series, target_summary

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed" / "population_clean_subset.csv"
PLOTS = ROOT / "plots"
RESULTS = ROOT / "submission_results"

def save(fig, name):
    fig.tight_layout(); fig.savefig(PLOTS / name, dpi=160, bbox_inches="tight", facecolor="white"); plt.close(fig)

def main():
    PLOTS.mkdir(exist_ok=True); RESULTS.mkdir(exist_ok=True)
    df = pd.read_csv(DATA)
    df["year"] = pd.to_numeric(df["year"], errors="coerce").astype("Int16")
    df["value"] = pd.to_numeric(df["value"], errors="coerce")
    summary = target_summary(df); yearly = period_series(df); groups = group_aggregates(df)
    iqr_mask, z_mask = anomaly_masks(df)
    anomalies = pd.DataFrame({"rule":["IQR","abs(z) > 3","intersection"],"count":[int(iqr_mask.sum()),int(z_mask.sum()),int((iqr_mask & z_mask).sum())]})
    values = df["value"].to_numpy(dtype="float64")
    loop_value, numpy_value = mean_loop(values), mean_numpy(values)
    if not np.isclose(loop_value, numpy_value, rtol=1e-12, atol=1e-9): raise RuntimeError("Python and NumPy results differ")
    loop_time = median_seconds(mean_loop, values); numpy_time = median_seconds(mean_numpy, values)
    summary.to_frame("value").to_csv(RESULTS / "lr2_summary.csv")
    groups.to_csv(RESULTS / "lr2_group_aggregates.csv"); anomalies.to_csv(RESULTS / "lr2_anomalies.csv", index=False)
    (RESULTS / "lr2_vectorization.json").write_text(json.dumps({"python_loop_value":loop_value,"numpy_value":numpy_value,"python_loop_seconds":loop_time,"numpy_seconds":numpy_time,"speedup":loop_time/numpy_time}, indent=2), encoding="utf-8")
    sns.set_theme(style="whitegrid"); plt.rcParams.update({"font.family":"DejaVu Sans","axes.titleweight":"bold"})
    groups = groups.sort_values("median", ascending=False); values_m = df["value"] / 1e6
    fig,ax=plt.subplots(figsize=(8.6,4.7)); ax.hist(values_m,bins=42,color="#2D6A9F",edgecolor="white"); ax.axvline(df.value.mean()/1e6,color="#E07A5F",lw=2,label=f"Mean {df.value.mean()/1e6:.2f} M"); ax.axvline(df.value.median()/1e6,color="#2A9D8F",lw=2,label=f"Median {df.value.median()/1e6:.2f} M"); ax.set(title="Population distribution",xlabel="Population, million",ylabel="Observations"); ax.legend(); save(fig,"01_hist.png")
    fig,ax=plt.subplots(figsize=(8.6,4.9)); p=df.assign(value_m=values_m); sns.boxplot(data=p,x="income_group",y="value_m",order=groups.index,hue="income_group",palette="Blues_r",legend=False,showfliers=False,ax=ax); ax.set(title="Population by income group",xlabel="Income group",ylabel="Population, million"); ax.tick_params(axis="x",rotation=18); save(fig,"02_groups.png")
    fig,ax=plt.subplots(figsize=(8.6,4.7)); ax.plot(yearly.year,yearly["median"]/1e6,color="#2D6A9F",lw=2.4); ax.fill_between(yearly.year,yearly["median"]/1e6,alpha=.15,color="#2D6A9F"); ax.set(title="Median population by year",xlabel="Year",ylabel="Median population, million"); save(fig,"03_time.png")
    fig,ax=plt.subplots(figsize=(8.6,4.7)); bars=ax.bar(groups.index,groups["median"]/1e6,color=sns.color_palette("Blues_r",len(groups))); ax.bar_label(bars,fmt="%.1f",padding=3); ax.tick_params(axis="x",rotation=18); ax.set(title="Median population by income group",xlabel="Income group",ylabel="Population, million"); save(fig,"04_bars.png")
    df["decade"]=(df.year.astype(int)//10*10).astype(str)+"s"; pivot=df.pivot_table(index="income_group",columns="decade",values="value",aggfunc="median")/1e6
    fig,ax=plt.subplots(figsize=(8.6,4.8)); sns.heatmap(pivot,annot=True,fmt=".1f",cmap="YlGnBu",linewidths=.5,ax=ax); ax.set(title="Median population by income and decade",xlabel="Decade",ylabel="Income group"); save(fig,"05_heatmap.png")
    fig,ax=plt.subplots(figsize=(8.6,4.8)); ax.scatter(df.loc[~iqr_mask,"year"],df.loc[~iqr_mask,"value"]/1e6,s=9,alpha=.25,color="#6C8EAD",label="Regular"); ax.scatter(df.loc[iqr_mask,"year"],df.loc[iqr_mask,"value"]/1e6,s=18,alpha=.8,color="#D1495B",label="IQR anomaly"); ax.set(title="Population anomalies",xlabel="Year",ylabel="Population, million"); ax.legend(); save(fig,"06_anomalies.png")
    print(summary.to_string()); print("\nGroups:\n",groups.to_string()); print("\nAnomalies:\n",anomalies.to_string(index=False)); print(f"\nNumPy speedup: {loop_time/numpy_time:.2f}x")

if __name__ == "__main__": main()

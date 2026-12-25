"""Country-level descriptive analysis and exploratory tests."""
import json
import numpy as np
from scipy import stats
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans, DBSCAN
from sklearn.decomposition import PCA
from .analysis import load_data, snapshot, OUT

def run():
    df = load_data()
    s = snapshot(df, 2019)
    low = np.exp(s.loc[s.income=="Low income","log_population"])
    high = np.exp(s.loc[s.income=="High income","log_population"])
    groups = [np.exp(g.log_population) for _,g in s.groupby("income")]
    wide = df[df.year.isin([1990,2019])].pivot(index="country_code",columns="year",values="value").dropna()
    tests = {
        "mann_whitney_low_high": float(stats.mannwhitneyu(low,high,alternative="two-sided").pvalue),
        "kruskal_four_groups": float(stats.kruskal(*groups).pvalue),
        "wilcoxon_1990_2019": float(stats.wilcoxon(wide[1990],wide[2019]).pvalue)}
    ordered = sorted(tests, key=tests.get)
    adjusted, previous = {}, 0
    for i, key in enumerate(ordered):
        previous = min(1.0, max(previous, (len(ordered)-i)*tests[key]))
        adjusted[key] = previous
    result = {"median_1960": float(df[df.year==1960].value.median()),
              "median_2024": float(df[df.year==2024].value.median()),
              "median_low_2019": float(low.median()), "median_high_2019": float(high.median()),
              "p_raw": tests, "p_holm": adjusted, "paired_countries": len(wide)}
    annual = df.groupby("year").value.median()
    series = annual.to_numpy()
    tail = series[-5:]
    naive = np.repeat(series[-6],5)
    result["median_series_naive_mae"] = float(np.mean(np.abs(tail-naive)))
    result["median_series_naive_mape"] = float(np.mean(np.abs((tail-naive)/tail))*100)
    result["largest_change_year"] = int(annual.index[1:][np.argmax(np.abs(np.diff(series)))])
    z = StandardScaler().fit_transform(s[["log_population","growth5"]])
    result["inertia"] = {str(k): float(KMeans(n_clusters=k,n_init=20,random_state=42).fit(z).inertia_)
                         for k in range(2,7)}
    db = DBSCAN(eps=.65,min_samples=5).fit_predict(z)
    result["dbscan"] = {"clusters": len(set(db)-{-1}), "noise": int(np.sum(db==-1))}
    result["pca_variance"] = PCA(n_components=2).fit(z).explained_variance_ratio_.tolist()
    logs = np.log(s.log_population.apply(np.exp))
    q1,q3 = np.quantile(logs,[.25,.75])
    result["log_iqr_outliers"] = int(((logs<q1-1.5*(q3-q1)) | (logs>q3+1.5*(q3-q1))).sum())
    med = np.median(logs)
    mad = np.median(np.abs(logs-med))
    result["log_mad_outliers"] = int((.67448975*np.abs(logs-med)/mad>3.5).sum())
    # Compare medians within each region where both income categories occur.
    result["regional_low_minus_high"] = {}
    for region,g in s.groupby("region"):
        lo = np.exp(g.loc[g.income=="Low income","log_population"])
        hi = np.exp(g.loc[g.income=="High income","log_population"])
        if len(lo) and len(hi):
            result["regional_low_minus_high"][region] = float(lo.median()-hi.median())
    OUT.mkdir(exist_ok=True)
    (OUT/"exploration.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
    return result

if __name__ == "__main__":
    print(run())

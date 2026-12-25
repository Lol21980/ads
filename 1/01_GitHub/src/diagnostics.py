"""Supplementary diagnostics for the report."""
import json
import re
import time
from collections import Counter
import numpy as np
import pandas as pd
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler
from .analysis import load_data, snapshot, fit_forecast, forecast, OUT

def run():
    df=load_data()
    s=snapshot(df)
    annual=df.groupby("year").value.median()
    trend=annual.rolling(5,center=True).mean().dropna()
    residual=(annual.loc[trend.index]-trend).to_numpy()
    rng=np.random.default_rng(42)
    boot=[np.median(rng.choice(np.exp(s.log_population),len(s),replace=True)) for _ in range(2000)]
    raw=np.exp(s.log_population)
    z=StandardScaler().fit_transform(s[["log_population","growth5"]])
    model=fit_forecast(df,2019)
    prep=model.steps[0][1]
    names=prep.get_feature_names_out()
    coef=model.steps[-1][1].coef_
    curve=[]
    for end in [1989,1999,2009,2014]:
        fitted=fit_forecast(df,end)
        errors=[]
        for _,g in df.groupby("country_code"):
            h=g[g.year<=end].tail(6)
            future=g[(g.year>end)&(g.year<=end+5)]
            if len(h)!=6 or len(future)!=5:continue
            pred=forecast(fitted,h.value,h.region.iloc[-1],5)
            errors.extend(np.abs(future.value.to_numpy()-pred))
        curve.append({"origin":end,"mae":float(np.mean(errors))})
    words=Counter(re.findall(r"[a-z]+"," ".join(s.country_name.str.lower())))
    result={"bootstrap_median_2019":np.quantile(boot,[.025,.975]).tolist(),
            "pearson_raw_log":float(np.corrcoef(raw,s.log_population)[0,1]),
            "spearman_raw_log":float(pd.Series(raw).corr(s.log_population,method="spearman")),
            "acf_residual":{str(k):float(np.corrcoef(residual[k:],residual[:-k])[0,1]) for k in range(1,11)},
            "pca_components":PCA().fit(z).components_.tolist(),
            "ridge_coefficients":dict(zip(names.tolist(),map(float,coef))),
            "ridge_origins":curve,"name_words":words.most_common(8)}
    try:
        import polars as pl
        import tempfile
        from pathlib import Path
        from .benchmark import median_time
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"data.csv";df.to_csv(path,index=False)
            operations={
              "read":(lambda:pd.read_csv(path),lambda:pl.read_csv(path)),
              "filter":(lambda:df[df.year>=2000],lambda:pldf.filter(pl.col("year")>=2000))}
            pldf=pl.read_csv(path)
            result["pandas_polars"]={k:[median_time(a),median_time(b)] for k,(a,b) in operations.items()}
    except ImportError:
        result["pandas_polars"]=None
    OUT.mkdir(exist_ok=True)
    (OUT/"diagnostics.json").write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
    return result

if __name__=="__main__":
    print(json.dumps(run(),ensure_ascii=False,indent=2))

from __future__ import annotations
import numpy as np
from scipy.stats import kruskal, mannwhitneyu
from statsmodels.stats.proportion import proportions_ztest
from .lr3_core import load_data

def bootstrap_median(values,n_boot=2000,seed=42):
    rng=np.random.default_rng(seed); values=np.asarray(values,float); values=values[~np.isnan(values)]
    med=np.array([np.median(rng.choice(values,len(values),replace=True)) for _ in range(n_boot)])
    return np.percentile(med,[2.5,97.5])

def calculate():
    df=load_data(); v=df.value.to_numpy(float); low=df.loc[df.income_group.eq("Low income"),"value"]; high=df.loc[df.income_group.eq("High income"),"value"]
    groups=[g.value.to_numpy() for _,g in df.groupby("income_group")]; before=df.year<2000; flag=df.value>np.median(v)
    count=np.array([(flag&before).sum(),(flag&~before).sum()]); nobs=np.array([before.sum(),(~before).sum()])
    return {"mean":v.mean(),"median":np.median(v),"skew":df.value.skew(),"log_skew":np.log1p(df.value).skew(),"bootstrap":bootstrap_median(v).tolist(),"p_mannwhitney":mannwhitneyu(low,high).pvalue,"p_kruskal":kruskal(*groups).pvalue,"p_proportions":proportions_ztest(count,nobs)[1]}

if __name__=="__main__": print(calculate())

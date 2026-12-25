from __future__ import annotations
import numpy as np
from statsmodels.tsa.seasonal import seasonal_decompose
from .lr3_core import load_data

def build_series(): return load_data().groupby("year").value.median().sort_index()
def decompose(period=10): return seasonal_decompose(build_series(),model="additive",period=period,extrapolate_trend="freq")
def naive_forecasts(h=5,season=10,k=5):
    s=build_series(); train,tail=s.iloc[:-h],s.iloc[-h:]
    return tail,{"last":np.repeat(train.iloc[-1],h),"seasonal":train.iloc[-season:-season+h].to_numpy(),"mean_k":np.repeat(train.iloc[-k:].mean(),h)}
if __name__=="__main__": print(build_series().tail())

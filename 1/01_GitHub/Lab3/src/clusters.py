from __future__ import annotations
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from .lr3_core import ROOT

def main(k=2):
    f=pd.read_parquet(ROOT/"data"/"processed"/"features.parquet"); excluded={"record_id","target_value","target_income","country_code","region","decade","income_freq","income_records"}
    cols=[c for c in f if c not in excluded and pd.api.types.is_numeric_dtype(f[c])]; X=StandardScaler().fit_transform(f[cols].fillna(0)); labels=KMeans(n_clusters=k,n_init=20,random_state=42).fit_predict(X)
    out=ROOT/"data"/"processed"/"clusters.csv"; pd.DataFrame({"record_id":f.record_id,"cluster":labels}).to_csv(out,index=False); print(out)
if __name__=="__main__": main()

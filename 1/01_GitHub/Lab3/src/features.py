from __future__ import annotations
from .lr3_core import ROOT,load_data,build_features

def main():
    f=build_features(load_data()); out=ROOT/"data"/"processed"/"features.parquet"; out.parent.mkdir(parents=True,exist_ok=True); f.to_parquet(out,index=False); print(f"Saved {len(f)} rows and {len(f.columns)} columns: {out}")
if __name__=="__main__": main()

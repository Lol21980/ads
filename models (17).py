from __future__ import annotations
import json,joblib,pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier,RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder,StandardScaler
from sklearn.inspection import permutation_importance
from .lr3_core import ROOT

def main():
    f=pd.read_parquet(ROOT/"data"/"processed"/"features.parquet"); models=ROOT/"models"; models.mkdir(exist_ok=True)
    excluded={"record_id","target_value","target_income","income_freq","income_records"}; cats=["country_code","region","decade"]; nums=[c for c in f if c not in excluded|set(cats) and pd.api.types.is_numeric_dtype(f[c])]
    X=f[nums+cats]; y=f.target_value; prep=ColumnTransformer([("num",StandardScaler(),nums),("cat",OneHotEncoder(handle_unknown="ignore"),cats)]); reg=Pipeline([("prep",prep),("model",RandomForestRegressor(n_estimators=80,min_samples_leaf=2,n_jobs=-1,random_state=42))]); reg.fit(X,y); joblib.dump(reg,models/"regressor.joblib")
    sample=X.sample(min(3000,len(X)),random_state=42); sample_y=y.loc[sample.index]
    perm=permutation_importance(reg,sample,sample_y,n_repeats=2,random_state=42,scoring="neg_mean_absolute_error",n_jobs=-1)
    importance=sorted([{"feature":name,"importance":float(value)} for name,value in zip(X.columns,perm.importances_mean)],key=lambda row:row["importance"],reverse=True)[:10]
    (models/"importance.json").write_text(json.dumps(importance,ensure_ascii=False,indent=2),encoding="utf-8")
    ccats=["region","decade"]; cnums=nums; Xc=f[cnums+ccats]; yc=f.target_income; cprep=ColumnTransformer([("num",StandardScaler(),cnums),("cat",OneHotEncoder(handle_unknown="ignore"),ccats)]); cls=Pipeline([("prep",cprep),("model",RandomForestClassifier(n_estimators=100,min_samples_leaf=2,n_jobs=-1,class_weight="balanced",random_state=42))]); cls.fit(Xc,yc); joblib.dump(cls,models/"classifier.joblib")
    print(models)
if __name__=="__main__": main()

"""Reproducible country-level analysis and fixed-origin forecasts."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.linear_model import Ridge, LogisticRegression
from sklearn.cluster import KMeans
from sklearn.metrics import mean_absolute_error, mean_squared_error, f1_score, accuracy_score, silhouette_score, confusion_matrix
from sklearn.model_selection import train_test_split

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/population.csv"
OUT = ROOT / "results"

def load_data():
    df = pd.read_csv(DATA)
    required = ["country_name", "country_code", "region", "income_group", "year", "value"]
    if not set(required).issubset(df.columns):
        raise ValueError("Missing columns")
    if df.duplicated(["country_code", "year"]).any() or (df.value <= 0).any():
        raise ValueError("Duplicate keys or nonpositive population")
    if df[required].isna().any().any():
        raise ValueError("Missing required values")
    return df.sort_values(["country_code", "year"]).reset_index(drop=True)

def estimator(numbers, categories, model):
    prep = ColumnTransformer([
        ("numeric", StandardScaler(), numbers),
        ("category", OneHotEncoder(handle_unknown="ignore"), categories)
    ])
    return make_pipeline(prep, model)

def growth_features(history, region):
    growth = np.diff(np.log(np.asarray(history, dtype=float))) * 100
    if len(growth) < 5:
        raise ValueError("At least six consecutive years required")
    return {"lag1": float(growth[-1]), "mean3": float(growth[-3:].mean()),
            "mean5": float(growth[-5:].mean()), "region": str(region)}

def training_rows(df, end):
    rows, target = [], []
    for _, group in df[df.year <= end].groupby("country_code"):
        years = group.year.to_numpy()
        vals = group.value.to_numpy(dtype=float)
        region = group.region.iloc[0]
        for i in range(6, len(vals)):
            if not np.all(np.diff(years[i-6:i+1]) == 1):
                continue
            rows.append(growth_features(vals[i-6:i], region))
            target.append(float(np.log(vals[i] / vals[i-1]) * 100))
    return pd.DataFrame(rows), np.asarray(target)

def fit_forecast(df, origin):
    x, y = training_rows(df, origin)
    model = estimator(["lag1", "mean3", "mean5"], ["region"], Ridge(alpha=10.0))
    return model.fit(x, y)

def forecast(model, history, region, horizon):
    if not 1 <= horizon <= 10:
        raise ValueError("Horizon must be 1–10 years")
    values = list(map(float, history))
    result = []
    for _ in range(horizon):
        x = pd.DataFrame([growth_features(values, region)])
        rate = float(model.predict(x)[0])
        next_value = values[-1] * np.exp(rate / 100)
        values.append(next_value)
        result.append(float(next_value))
    return result

def evaluate(df, origin, end):
    model = fit_forecast(df, origin)
    rows = []
    for code, group in df.groupby("country_code"):
        hist = group[group.year <= origin].tail(6)
        future = group[(group.year > origin) & (group.year <= end)]
        if len(hist) != 6 or list(hist.year) != list(range(origin-5, origin+1)) or list(future.year) != list(range(origin+1,end+1)):
            continue
        h = hist.value.tolist()
        pred = forecast(model, h, hist.region.iloc[-1], end-origin)
        drift = np.log(h[-1]/h[0])/5
        for k, (_, row) in enumerate(future.iterrows(), 1):
            rows.append({"country_code": code, "country_name": row.country_name,
                         "year": int(row.year), "horizon": k, "actual": float(row.value),
                         "ridge": pred[k-1], "last": float(h[-1]),
                         "drift": float(h[-1] * np.exp(drift*k))})
    return pd.DataFrame(rows), model

def metrics(frame):
    result = {}
    for col in ["last", "drift", "ridge"]:
        a, b = frame.actual.to_numpy(), frame[col].to_numpy()
        result[col] = {"mae": float(mean_absolute_error(a,b)),
                       "rmse": float(np.sqrt(mean_squared_error(a,b))),
                       "mape": float(np.mean(np.abs((a-b)/a))*100)}
    return result

def snapshot(df, year=2019):
    rows = []
    for code, g in df[df.year <= year].groupby("country_code"):
        h = g.tail(6)
        if list(h.year) != list(range(year-5,year+1)):
            continue
        vals = h.value.to_numpy(dtype=float)
        rows.append({"country_code": code, "country_name": h.country_name.iloc[-1],
                     "region": h.region.iloc[-1], "income": h.income_group.iloc[-1],
                     "log_population": float(np.log(vals[-1])),
                     "growth5": float(np.log(vals[-1]/vals[0])*100/5)})
    return pd.DataFrame(rows)

def classification(s):
    nums, cats = ["log_population", "growth5"], ["region"]
    xtr, xte, ytr, yte = train_test_split(s[nums+cats], s.income, test_size=.25,
                                           stratify=s.income, random_state=42)
    model = estimator(nums, cats, LogisticRegression(max_iter=2000, class_weight="balanced"))
    model.fit(xtr, ytr)
    pred = model.predict(xte)
    majority = ytr.mode().iloc[0]
    return {"train_countries": len(xtr), "test_countries": len(xte),
            "accuracy": float(accuracy_score(yte,pred)),
            "macro_f1": float(f1_score(yte,pred,average="macro",zero_division=0)),
            "baseline_macro_f1": float(f1_score(yte,[majority]*len(yte),average="macro",zero_division=0)),
            "labels": sorted(s.income.unique().tolist()),
            "confusion": confusion_matrix(yte,pred,labels=sorted(s.income.unique())).tolist()}

def clustering(s):
    cols = ["log_population", "growth5"]
    z = StandardScaler().fit_transform(s[cols])
    scores = {}
    models = {}
    for k in range(2,7):
        model = KMeans(n_clusters=k, n_init=20, random_state=42).fit(z)
        scores[k] = float(silhouette_score(z,model.labels_))
        models[k] = model
    k = max(scores, key=scores.get)
    labels = models[k].labels_
    # Stable numbering ordered by mean population.
    order = sorted(set(labels), key=lambda i: s.loc[labels==i,"log_population"].mean())
    remap = {old: new+1 for new, old in enumerate(order)}
    out = s.copy()
    out["cluster"] = [remap[i] for i in labels]
    profiles = []
    for label, g in out.groupby("cluster"):
        examples = g.assign(distance=(g.log_population-g.log_population.median()).abs()).sort_values("distance")
        profiles.append({"cluster": int(label), "countries": len(g),
                         "median_population": float(np.exp(g.log_population.median())),
                         "mean_growth": float(g.growth5.mean()),
                         "examples": examples.country_name.head(3).tolist()})
    return out, {"k": k, "silhouette": scores, "profiles": profiles}

def run():
    import joblib
    OUT.mkdir(exist_ok=True)
    df = load_data()
    validation, _ = evaluate(df, 2014, 2019)
    test, model = evaluate(df, 2019, 2024)
    snap = snapshot(df)
    clusters, cluster_info = clustering(snap)
    val_metrics = metrics(validation)
    selected = min(val_metrics, key=lambda x: val_metrics[x]["mae"])
    result = {"rows": len(df), "countries": int(df.country_code.nunique()),
              "validation_origin": 2014, "test_origin": 2019, "test_end": 2024,
              "validation_countries": int(validation.country_code.nunique()),
              "test_countries": int(test.country_code.nunique()),
              "validation": val_metrics, "selected": selected, "test": metrics(test),
              "classification": classification(snap), "clustering": cluster_info,
              "sweden": test[test.country_code=="SWE"].to_dict(orient="records")}
    validation.to_csv(OUT/"validation.csv",index=False)
    test.to_csv(OUT/"test.csv",index=False)
    clusters.to_csv(OUT/"clusters.csv",index=False)
    (OUT/"metrics.json").write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
    joblib.dump(model, OUT/"growth_model.joblib")
    print(json.dumps({k:v for k,v in result.items() if k not in ["sweden","clustering"]},indent=2))
    return result

if __name__ == "__main__":
    run()

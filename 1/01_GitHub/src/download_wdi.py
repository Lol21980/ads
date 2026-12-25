"""Download a current WDI snapshot. Revisions may differ from the course snapshot."""
import json
from urllib.request import urlopen
from urllib.parse import urlencode
import pandas as pd
from .analysis import DATA

def pages(endpoint, **params):
    rows = []
    page = 1
    while True:
        query = urlencode({**params, "format":"json", "per_page":20000, "page":page})
        with urlopen("https://api.worldbank.org/v2/"+endpoint+"?"+query, timeout=90) as response:
            metadata, items = json.load(response)
        rows.extend(items or [])
        if page >= int(metadata["pages"]):
            return rows
        page += 1

def main():
    if DATA.exists():
        raise FileExistsError("Snapshot exists. Move it before downloading a new vintage.")
    countries = {c["id"]: c for c in pages("country")
                 if c["region"]["id"] != "NA" and c["incomeLevel"]["id"] != "NA"}
    rows = []
    for r in pages("country/all/indicator/SP.POP.TOTL", date="1960:2024"):
        c = countries.get(r.get("countryiso3code"))
        if c and r["value"] is not None and r["value"] > 0:
            year = int(r["date"])
            rows.append({"country_name":c["name"], "country_code":c["id"],
                         "region":c["region"]["value"], "income_group":c["incomeLevel"]["value"],
                         "indicator_code":"SP.POP.TOTL", "indicator_name":"Population, total",
                         "year":year, "value":r["value"], "decade":f"{year//10*10}s"})
    if not rows:
        raise RuntimeError("The API returned no usable rows.")
    DATA.parent.mkdir(parents=True,exist_ok=True)
    pd.DataFrame(rows).sort_values(["country_code","year"]).to_csv(DATA,index=False)
    print("Saved", len(rows), "rows to", DATA)

if __name__ == "__main__":
    main()

"""HTTP service for the validated five-year drift forecast."""
from contextlib import asynccontextmanager
import numpy as np
from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field
from .analysis import load_data, OUT
import json

frame = None

@asynccontextmanager
async def lifespan(app):
    global frame
    frame = load_data()
    yield
    frame = None

app = FastAPI(title="Population Analytics", version="2.0", lifespan=lifespan)

class Request(BaseModel):
    country_code: str = Field(pattern=r"^[A-Za-z]{3}$")
    origin: int = Field(default=2024, ge=1965, le=2024)
    horizon: int = Field(default=1, ge=1, le=10)

@app.get("/health")
def health():
    return {"status": "ok" if frame is not None else "unavailable",
            "rows": 0 if frame is None else len(frame), "method": "five-year log drift"}

@app.get("/groups/{name}/stats")
def stats(name: str):
    if frame is None:
        raise HTTPException(503, "Data unavailable")
    part = frame[frame.region.str.casefold() == name.strip().casefold()]
    if part.empty:
        raise HTTPException(404, "Region not found")
    return {"name": str(part.region.iloc[0]), "records": len(part),
            "median_population": float(part.value.median())}

@app.get("/features/inputs")
def features(limit: int = Query(3, ge=1, le=3)):
    # Ordered by use in the selected rule, without claiming statistical importance.
    return {"method": "five-year log drift", "inputs": [
        "population at origin", "population five years before origin", "forecast horizon"
    ][:limit]}

@app.post("/predict")
def predict(req: Request):
    if frame is None:
        raise HTTPException(503, "Data unavailable")
    country = frame[frame.country_code == req.country_code.upper()]
    if country.empty:
        raise HTTPException(404, "Country not found")
    h = country[(country.year >= req.origin-5) & (country.year <= req.origin)]
    if list(h.year) != list(range(req.origin-5, req.origin+1)):
        raise HTTPException(422, "Six consecutive historical observations required")
    first, last = float(h.value.iloc[0]), float(h.value.iloc[-1])
    rate = np.log(last/first)/5
    predictions = [{"year": req.origin+k, "population": round(float(last*np.exp(rate*k)))}
                   for k in range(1, req.horizon+1)]
    return {"country": str(h.country_name.iloc[-1]), "origin": req.origin,
            "method": "five-year log drift", "unit": "people", "forecast": predictions}

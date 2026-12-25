import tempfile
import unittest
from pathlib import Path
import sqlite3
from contextlib import closing
import math
import numpy as np
from fastapi.testclient import TestClient
from src.analysis import load_data, training_rows, evaluate, snapshot, classification, forecast, fit_forecast
from src.database import build
from src.service import app

class SystemTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.df = load_data()

    def test_keys_and_sweden(self):
        self.assertFalse(self.df.duplicated(["country_code","year"]).any())
        self.assertGreater(float(self.df.query("country_code == 'SWE' and year == 2024").value.iloc[0]), 0)

    def test_no_future_training(self):
        changed = self.df.copy()
        changed.loc[changed.year > 2019, "value"] *= 100
        x,y = training_rows(self.df,2019)
        xx,yy = training_rows(changed,2019)
        self.assertTrue(x.equals(xx))
        np.testing.assert_array_equal(y,yy)

    def test_forecast(self):
        model = fit_forecast(self.df,2019)
        pred = forecast(model,[100,101,102,103,104,105],"Europe & Central Asia",5)
        self.assertEqual(len(pred),5)
        self.assertTrue(all(x>0 for x in pred))
        with self.assertRaises(ValueError):
            forecast(model,[100]*6,"region",0)

    def test_country_split(self):
        s = snapshot(self.df)
        self.assertEqual(len(s),s.country_code.nunique())
        self.assertEqual(classification(s)["test_countries"],math.ceil(.25*len(s)))

    def test_api(self):
        with TestClient(app) as client:
            self.assertEqual(client.get("/health").status_code,200)
            response = client.post("/predict",json={"country_code":"SWE","origin":2019,"horizon":5})
            self.assertEqual(response.status_code,200)
            self.assertEqual(len(response.json()["forecast"]),5)
            self.assertEqual(response.json()["forecast"][-1]["year"],2024)
            self.assertEqual(client.post("/predict",json={"country_code":"ZZZ"}).status_code,404)
            self.assertEqual(client.post("/predict",json={"country_code":"SWE","horizon":0}).status_code,422)
            self.assertEqual(client.get("/groups/missing/stats").status_code,404)

    def test_database(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d)/"test.sqlite"
            build(path)
            with closing(sqlite3.connect(path)) as con:
                self.assertEqual(con.execute("SELECT COUNT(*) FROM observations").fetchone()[0],len(self.df))
            with self.assertRaises(FileExistsError):
                build(path)
            # Windows disallows deleting a file while SQLite still holds it open.
            path.unlink()
            self.assertFalse(path.exists())

if __name__ == "__main__":
    unittest.main()

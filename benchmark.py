"""Small reproducible benchmark on the bundled population snapshot."""
import json
import tempfile
import time
from pathlib import Path
import numpy as np
from .analysis import load_data, OUT

def median_time(fn, repeats=7):
    times=[]
    for _ in range(repeats):
        start=time.perf_counter()
        fn()
        times.append(time.perf_counter()-start)
    return float(np.median(times))

def run():
    df=load_data()
    values=df.value.to_numpy(dtype=float)
    slow=lambda: [np.log(float(v)) for v in values]
    fast=lambda: np.log(values)
    np.testing.assert_allclose(slow(),fast())
    with tempfile.TemporaryDirectory() as d:
        p=Path(d)
        df.to_csv(p/"data.csv",index=False)
        df.to_parquet(p/"data.parquet",index=False)
        import pandas as pd
        result={"rows":len(df),"loop_s":median_time(slow),"numpy_s":median_time(fast),
                "csv_bytes":(p/"data.csv").stat().st_size,
                "parquet_bytes":(p/"data.parquet").stat().st_size,
                "csv_read_s":median_time(lambda:pd.read_csv(p/"data.csv")),
                "parquet_read_s":median_time(lambda:pd.read_parquet(p/"data.parquet"))}
    OUT.mkdir(exist_ok=True)
    (OUT/"benchmark.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
    return result

if __name__ == "__main__":
    print(run())

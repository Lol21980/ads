import pandas as pd
from pandas.testing import assert_frame_equal
from .cleaning import clean_all


def compare(left, right):
    a = pd.read_parquet(left)
    b = pd.read_parquet(right)
    sort_cols = [
        c
        for c in ["dataset_id", "country_code", "indicator_code", "year"]
        if c in a.columns
    ]
    a = a.sort_values(sort_cols).reset_index(drop=True)
    b = b.sort_values(sort_cols).reset_index(drop=True)
    assert_frame_equal(a, b, check_dtype=True, check_like=True)
    print(f"Совпадают построчно и по типам: {len(a)} строк, {len(a.columns)} столбцов")


def check_idempotence(path):
    df = pd.read_parquet(path)
    again, _ = clean_all(df)
    assert_frame_equal(
        df.reset_index(drop=True), again.reset_index(drop=True), check_like=True
    )
    print("Очистка идемпотентна")


if __name__ == "__main__":
    import argparse

    ap = argparse.ArgumentParser()
    ap.add_argument("left")
    ap.add_argument("right", nargs="?")
    a = ap.parse_args()
    compare(a.left, a.right) if a.right else check_idempotence(a.left)

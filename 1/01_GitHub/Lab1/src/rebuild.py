import shutil
from .config import INTERIM, PROCESSED
from .pipeline import run


def rebuild(mode="full"):
    for directory in (INTERIM, PROCESSED):
        if directory.exists():
            shutil.rmtree(directory)
        directory.mkdir(parents=True)
    return run(mode)


if __name__ == "__main__":
    import argparse

    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["debug", "full"], default="full")
    rebuild(ap.parse_args().mode)

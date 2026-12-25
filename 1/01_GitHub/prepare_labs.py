"""Place course release files into each lab without overwriting existing files."""
from pathlib import Path
import shutil
import zipfile

root = Path(__file__).resolve().parent
def copy(stream, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        print("Already present:", path)
        return
    with path.open("xb") as target:
        shutil.copyfileobj(stream, target, 1024 * 1024)
    print("Created:", path)

if __name__ == "__main__":
    with zipfile.ZipFile(root / "RawData.zip") as archive:
        for name in archive.namelist():
            if name.endswith(".csv"):
                with archive.open(name) as stream:
                    copy(stream, root / "Lab1/data/raw" / Path(name).name)
    for target in ["data/population.csv"] + [
        f"Lab{i}/data/processed/population_clean_subset.csv" for i in (2,3,4)
    ]:
        with (root / "population.csv").open("rb") as stream:
            copy(stream, root / target)

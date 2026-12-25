from pathlib import Path
import json
from .features import main as features_main
from .clusters import main as clusters_main
from .models import main as models_main
from .lr3_core import ROOT

def main():
    features_main(); clusters_main(); models_main()
    required=[ROOT/"data/processed/features.parquet",ROOT/"models/regressor.joblib",ROOT/"models/classifier.joblib",ROOT/"models/importance.json"]
    for p in required:
        if not p.exists(): raise FileNotFoundError(p)
        print("OK:",p.relative_to(ROOT))
    print("DONE. Laboratory 3 completed successfully.")
if __name__=="__main__": main()

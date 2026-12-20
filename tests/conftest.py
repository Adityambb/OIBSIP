import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
for folder in ROOT.glob("Python-Task*"):
    sys.path.insert(0,str(folder))

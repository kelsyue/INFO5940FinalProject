from backend.runtime.settings import ROOT
from pathlib import Path
import sys
from backend.runtime.release import stage

if __name__ == "__main__":
    stage(ROOT, Path(sys.argv[1]).resolve())

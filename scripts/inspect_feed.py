from backend.sources.gtfs_import import inspect
from pathlib import Path
import sys

if __name__ == "__main__":
    try:
        print(inspect(Path(sys.argv[1])))
    except Exception:
        sys.exit("Rejected archive. Check permission, format and limits.")

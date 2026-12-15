from backend.runtime.release import exclusive, switch, HOME
from backend.runtime.security import preflight
from backend.storage.repository import Store
from backend.runtime.settings import DATA
from pathlib import Path
import sys

if __name__ == "__main__":
    with exclusive():
        preflight()
        Store(DATA, "Verifier")
        switch(
            Path((HOME / "previous").read_text())
            if sys.argv[1] == "--previous"
            else Path(sys.argv[1])
        )

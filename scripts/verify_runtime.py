from backend.runtime.security import preflight
from backend.runtime.tls import active, inspect
from backend.runtime.settings import DATA
from backend.storage.repository import Store

if __name__ == "__main__":
    preflight()
    print(inspect(active()))
    Store(DATA, "Verifier")
    print("Storage and certificate checks passed")

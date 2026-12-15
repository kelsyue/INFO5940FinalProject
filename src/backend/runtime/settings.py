from pathlib import Path
import tomllib

ROOT = Path(__file__).resolve().parents[3]
CONFIG = tomllib.loads((ROOT / "config/defaults.toml").read_text())
ORIGIN = "https://localhost:8443"
assert CONFIG["origin"] == ORIGIN and CONFIG["endpoint"] == "http://127.0.0.1:11434"
HOME = Path.home() / "Library/Application Support/BigRedRoutes"
MOUNT = Path("/Volumes/BigRedRoutes")
DATA = MOUNT / "private"
AUDIT = Path("/Library/Application Support/BigRedRoutes/Audit/security.jsonl")

#!/usr/bin/env bash
# Install locked project dependencies and build the frontend; does not provision macOS.
set -euo pipefail

fail() { printf 'Error: %s\n' "$*" >&2; exit 1; }
[[ "$(id -u)" != 0 ]] || fail 'Run as your ordinary macOS user, not with sudo.'
repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)"
cd "$repo_root"

for name in python3.11 node npm; do
  command -v "$name" >/dev/null 2>&1 || fail "$name is required. Install the documented prerequisite first."
done
[[ -f requirements.lock && -f package-lock.json && -f package.json ]] || fail 'Project lockfiles or package.json are missing.'
python3.11 -c 'import sys; assert sys.version_info[:2] == (3, 11)' || fail 'Python 3.11 is required.'
[[ "$(node -p 'process.versions.node.split(".")[0]')" == 22 ]] || fail 'Node.js 22 is required.'

venv="$repo_root/.venv"
if [[ -e "$venv" || -L "$venv" ]]; then
  [[ -d "$venv" && ! -L "$venv" && -O "$venv" && -f "$venv/pyvenv.cfg" && -x "$venv/bin/python" ]] || fail 'Existing .venv is unsafe or incomplete. Inspect it; this script will not replace it.'
  "$venv/bin/python" -c 'import pathlib, sys; assert sys.version_info[:2] == (3, 11); assert pathlib.Path(sys.prefix).resolve() == pathlib.Path(sys.argv[1]).resolve(); assert sys.prefix != sys.base_prefix' "$venv" || fail 'Existing .venv is not a working Python 3.11 environment for this checkout. Inspect it.'
else
  printf '%s\n' 'Creating .venv with Python 3.11.'
  python3.11 -m venv "$venv"
fi
[[ ! -L "$repo_root/node_modules" ]] || fail 'node_modules is a symlink. Inspect it before running npm ci.'
printf '%s\n' 'Installing hash-checked Python dependencies from requirements.lock.'
"$venv/bin/python" -m pip install --require-hashes -r requirements.lock
printf '%s\n' 'Installing locked npm dependencies; npm ci replaces this checkout’s node_modules.'
npm ci --ignore-scripts
printf '%s\n' 'Building the frontend.'
npm run build
"$venv/bin/python" -c 'import cryptography, sys; print("Python:", sys.executable); print("cryptography:", cryptography.__version__)'
[[ -f dist/index.html ]] || fail 'Frontend build did not create dist/index.html.'
printf '\n%s\n' 'Dependency installation and frontend build completed.'
printf '%s\n' 'This script cannot activate your current shell. From the repository root run:'
printf '%s\n' '  source .venv/bin/activate' '  export PYTHONPATH="$PWD/src:$PWD"' '  export PYTHONDONTWRITEBYTECODE=1'
printf '%s\n' 'Next follow the README macOS security and runtime verification steps.'

# Build instructions

Use Python 3.11 and Node 22. From the repository root, create and activate `.venv`, install `requirements.lock` with `python -m pip install --require-hashes -r requirements.lock`, install JavaScript dependencies with `npm ci --ignore-scripts`, set `PYTHONPATH="$PWD/src:$PWD"`, and run `npm run build`. See `docs/operator-guide.md` for protected installation and release steps. The frontend build passed in the current checkout. A clean installation on another laptop remains unverified.

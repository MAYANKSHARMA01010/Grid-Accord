# Setup and verification

Run commands from the repository root unless a command explicitly changes directory.
The local workflow is tested on macOS. Scripts use `.venv/bin/python`, so Windows
users need a Unix-like environment such as WSL or must adapt the interpreter path.

## Use the hosted demo

Open [Grid Accord](https://grid-accord.vercel.app) without installing anything.
Choose a scenario and run a policy or comparison. The first request may take
50 seconds or more while the free backend wakes up. See [deployment](deployment.md)
for service links, environment variables, persistence and limits.

## Prerequisites

Use Python 3.12+ and Node.js 22.13+ with npm. Versions used for recent verification
are Python from the local `.venv`, Node 22.13 and the versions pinned in requirements
and `frontend/package-lock.json`. Newer interpreter/package combinations still
need verification; do not upgrade dependencies as part of ordinary installation.

## Install

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.txt
npm --prefix frontend ci
```

The combined development requirements include API tests and data preparation.
For only the API/demo runtime, install `backend/requirements.txt` instead.
Frontend dependencies use `npm ci` to preserve the committed lockfile.

If an existing environment was created by uv without pip, either install with
`uv pip install --python .venv/bin/python -r requirements-dev.txt` or initialise
pip using `.venv/bin/python -m ensurepip` before `make install`. The current local
environment uses uv; its combined requirement resolution was checked without
changing installed packages.

## Run the demo

```sh
python3 scripts/demo.py
```

The API listens on 127.0.0.1:8011; the dashboard listens on 127.0.0.1:3000.
The launcher waits for readiness and leaves existing processes alone if ports are
occupied. Ctrl+C stops services it started. Override both ports when needed:

```sh
python3 scripts/demo.py --api-port 8012 --web-port 3001
```

For separate terminals, see the [backend](../backend/README.md) and
[frontend](../frontend/README.md) instructions. `GRID_ACCORD_API_URL` configures the
Next.js server proxy; it is not a browser credential. An optional example is in
[frontend/.env.example](../frontend/.env.example). Restart development or rebuild
production after changing the proxy destination.

## Verify

```sh
make check
python3 scripts/demo.py --smoke
```

Equivalent commands without Make:

```sh
.venv/bin/python -m unittest discover -s engine/tests -v
.venv/bin/python -m unittest discover -s backend/tests -v
npm --prefix frontend run build
npm --prefix frontend run typecheck
.venv/bin/python scripts/check_docs.py
```

The smoke test starts real services, checks dashboard HTML and runs the engine
through the frontend proxy, then stops both. It does not replace browser checks
for changed UI. Use free ports for an isolated check alongside an existing demo.

## Backend modes and storage

Without `GRID_ACCORD_DEMO_MODE=1`, the local API accepts custom validated
scenarios. Hosted deployments must enable the flag to restrict inputs to the
published cases. Set `DATABASE_URL` in the backend environment to enable Postgres
persistence; omit it for memory-only local runs. The API does not automatically
load `backend/.env.example`; configure the process environment or provider secrets.
Never put the database URL in frontend environment variables.

## Full measurement data

The demo and existing reports work without the large measurement files. To
regenerate dataset audits and forecasts, install Git LFS and fetch the snapshots:

```sh
git lfs install
git lfs pull
.venv/bin/python scripts/data/validate_datasets.py
```

For a fresh lightweight clone, `GIT_LFS_SKIP_SMUDGE=1 git clone <repository-url>`
defers binary downloads. Keep manifests and attribution with any copied datasets.
See [dataset documentation](datasets.md) before interpreting units or joining clocks.

## Regenerate experiments

```sh
make optimise
make forecast
make rolling
```

Optimisation uses committed synthetic scenarios. Forecasting and rolling-control
regeneration need the corresponding measurement files. Forecast predictions are
written to ignored `data/processed/forecasting`; compact reports are written to
`data/reports`. Review report diffs before committing them. Do not run dataset
preparation simply to start the dashboard.

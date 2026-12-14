# Script inventory

Run scripts from the repository root using the installed `.venv`. See
[setup](../docs/setup.md) for prerequisites.

| Script | Purpose | Needs full measurement data? | Output |
| --- | --- | --- | --- |
| `demo.py` | Start/stop local API and frontend | No | Terminal logs |
| `smoke_demo.py` | Check a running frontend/API proxy and actual solves | No | Terminal verdict |
| `check_docs.py` | Validate tracked Markdown local links | No | Terminal diagnostics |
| `run_optimisation.py` | Compare synthetic benchmark cases | No | Optimisation report |
| `run_forecasting.py` | Evaluate independent feeder/solar forecasts | Yes | Forecast report and local predictions |
| `run_rolling_control.py` | Compare fixed and rolling solar control | MPVBench | Rolling report |
| `data/prepare_datasets.py` | Download/convert approved dataset scope | Downloads sources | Parquet snapshots and manifests |
| `data/validate_datasets.py` | Verify snapshot hashes, schemas and references | Yes | Validation report |
| `data/audit_datasets.py` | Profile usable measurements and select inputs | Yes | Quality reports, selection config and audit guide |

## Demo lifecycle

`python3 scripts/demo.py` starts loopback services after checking free ports.
`--smoke` verifies real HTTP delivery and runs policies through the frontend proxy,
then shuts down. Select ports with `--api-port` and `--web-port`. The launcher
never installs dependencies or terminates unrelated processes.

Check an existing service with `python3 scripts/smoke_demo.py --url http://127.0.0.1:3000`.
For the hosted stack, use `python3 scripts/smoke_demo.py --url https://grid-accord.vercel.app`.
This executes real public runs and writes synthetic records; allow a free-host
cold start. It checks HTTP/model behaviour, not browser layout or accessibility.

## Data and experiments

Do not rerun preparation to start the app. Dataset preparation can download large
files and writes snapshots; inspect `--help` and source prerequisites first.
Forecast and rolling experiments are offline evaluations, not live telemetry.
Large predictions stay under ignored `data/processed`; compact reports are reviewed
before committing. See [methods](../docs/README.md) for each experiment protocol.

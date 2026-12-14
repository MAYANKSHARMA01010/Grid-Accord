# Grid Accord

Grid Accord is a working research prototype for coordinating EV charging, solar
and stationary storage across electrically connected buildings. A Next.js
dashboard calls a FastAPI service backed by a Python simulation and optimisation
engine. Results describe synthetic network scenarios, not a field installation.

## Hosted demo

Open [Grid Accord](https://grid-accord.vercel.app) or follow the
[judge walkthrough](docs/demo-guide.md). The API runs on Render,
synthetic run records persist in Neon, and a [Hugging Face Space](https://huggingface.co/spaces/Manku69/grid-accord)
mirrors the dashboard. Free backend cold starts may take 50 seconds or more.
See [deployment details and verification](docs/deployment.md).

## Quick start

Prerequisites: Python 3.12 or newer, Node.js 22.13 or newer, npm, and Git.
Use the same pinned dependencies as this repository; see the
[setup guide](docs/setup.md) for environment details and dataset installation.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.txt
npm --prefix frontend ci
python3 scripts/demo.py
```

Open [the local dashboard](http://127.0.0.1:3000). The launcher starts the API on
127.0.0.1:8011 and the frontend on 127.0.0.1:3000. Ctrl+C stops its services.
Use `--api-port 8012 --web-port 3001` if a port is occupied.

The demo uses committed scenarios and compact reports. Downloading the full
measurement collection is **not required** to run it. Dataset audits and forecast
regeneration require [Git LFS data](data/datasets/README.md).

## Common commands

| Command from repository root | Purpose |
| --- | --- |
| `make demo` | Start both local services |
| `make smoke` | Start, check the HTTP page/API proxy and real engine, then stop |
| `make check` | Python tests, TypeScript checks, production build and local documentation links |
| `make test` | Engine and backend tests only |
| `make docs` | Verify local Markdown links |
| `make help` | List supported tasks |

`make` is optional; equivalent commands appear in the [setup guide](docs/setup.md).

## Project layout

```text
Grid-Accord/
├── backend/              FastAPI routes, validation, run service and API tests
├── frontend/             Next.js app, API client, types and self-hosted font licence
├── engine/               Python forecasts, optimiser, simulations and engine tests
├── configs/              Versioned scenario assumptions and dataset selection
├── data/
│   ├── datasets/         Licensed Parquet snapshots and source manifests via Git LFS
│   ├── reports/          Compact committed evaluation and quality reports
│   ├── raw/              Ignored source downloads
│   ├── interim/          Ignored temporary transformations
│   └── processed/        Ignored regenerated predictions
├── deployment/           Hugging Face static mirror configuration
├── scripts/              Demo lifecycle, experiment runners and dataset utilities
├── docs/                 Setup, architecture, model methods and troubleshooting
├── submission/           Submission draft, video script and release checklist
├── .impeccable/          Development-only design decisions and review records
├── .stitch/              Development-only design proposal and metadata
├── Makefile              Root-level development commands
├── requirements-dev.txt  Combined Python development dependencies
├── PRODUCT.md            Confirmed purpose, users and modelling constraints
└── DESIGN.md             Implemented visual tokens and component guidance
```

See [repository conventions](docs/repository.md) for file ownership and storage
rules. Design reference files are not served by the application.

## Documentation

Start with the [documentation index](docs/README.md), then:

- [Setup and checks](docs/setup.md)
- [Implemented architecture](docs/architecture.md)
- [API contract](backend/README.md) and [dashboard workflow](frontend/README.md)
- [Engine methods](engine/README.md) and [data provenance](docs/datasets.md)
- [Troubleshooting](docs/troubleshooting.md)
- [Contributing](CONTRIBUTING.md)
- [Submission materials](submission/README.md)

## Model scope

The network is a lossless shared bus with capacity limits, not an AC power-flow
or protection study. Vehicle and stationary battery conversion losses are
modelled. Independent datasets are not a measured campus. Perfect-information
optimisation and forecast-driven control are reported separately. Evaluation
includes service improvements, small energy reductions and regressions; no
annual savings or deployment safety guarantee is established.

## Licence

Application source is [MIT licensed](LICENSE). External data and font assets
retain their own licences. See [dataset attribution](data/datasets/ATTRIBUTION.md)
and the [font licence](frontend/public/licenses/source-sans-3-OFL.txt).

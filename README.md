# Grid Accord

Coordinated energy sharing and EV charging for connected building complexes.

Grid Accord will model how buildings can coordinate solar generation, battery
storage and EV charging while respecting electrical capacity and vehicle departure
requirements. The initial deliverable is a digital prototype with a simulation
engine, API and dashboard.

## Repository structure

```text
Grid-Accord/
├── frontend/          # Next.js / React dashboard
│   ├── src/
│   │   ├── app/       # Routes and layouts
│   │   ├── components/ # Reusable UI components
│   │   ├── lib/       # API client and frontend utilities
│   │   └── types/     # Frontend data types
│   ├── public/        # Static assets
│   └── tests/         # Frontend checks
├── backend/           # FastAPI application
│   ├── app/
│   │   ├── api/v1/    # Versioned HTTP endpoints
│   │   ├── core/      # Settings and application infrastructure
│   │   ├── schemas/   # Request and response validation
│   │   └── services/  # Use cases coordinating the engine
│   └── tests/         # API and service tests
├── engine/            # Framework-independent Python modelling code
│   ├── src/grid_accord/
│   │   ├── data/      # Loading, cleaning and feature preparation
│   │   ├── forecasting/
│   │   ├── optimization/
│   │   ├── simulation/
│   │   └── evaluation/
│   └── tests/         # Model constraints and evaluation checks
├── configs/scenarios/ # Reproducible scenario definitions
├── data/              # Versioned Parquet datasets via Git LFS and local working data
├── notebooks/         # Exploration and experiment notebooks
├── scripts/           # Data and experiment entry points
├── docs/              # Architecture and contributor guidance
├── infra/             # Future container and deployment configuration
└── submission/        # Written submission, video script and assets
```

## Status

The [dashboard](frontend/README.md) runs scenarios and displays API-computed building flows, vehicle service and policy comparisons. The Python simulation, optimisation and forecasting
prototypes are implemented, with a runnable [FastAPI backend](backend/README.md). Project-ready external Parquet measurements and
reproducible preparation/validation scripts are available under `data/datasets`
and `scripts/data`. Install Git LFS and run `git lfs pull` to fetch binary data.
See the [dataset guide](data/datasets/README.md) for exact scope and licences.

Empty directories are tracked with `.gitkeep` files; remove a placeholder when
adding files to its directory.

## Implementation direction

- Frontend: Next.js / React with TypeScript.
- Backend: Python / FastAPI.
- Engine: Python modules independent of the web framework.
- Configuration: explicit scenario assumptions and dataset versions.

The frontend calls the backend. Backend services invoke the engine; modelling
logic should not be duplicated in API handlers or frontend components. See
[architecture](docs/architecture.md), [contributing](CONTRIBUTING.md) and the
[data policy](data/README.md).

## First milestones

1. Completed: [dataset audit](docs/data-audit.md), quality reports and forecasting splits.
2. Completed: three-building synthetic network and EV request schema.
3. Completed: baseline, constrained optimisation and rolling forecast control.
4. Completed: local FastAPI endpoints and an interactive dashboard.
5. Completed: policy comparisons, including mixed results and explicit limitations.

The campus network is a simulated scenario, not a verified installation at
Garching or a Max Planck institute. Measured data, estimates and simulated inputs
must remain distinguishable.

## Licence

Application source code is covered by [MIT](LICENSE). External datasets and
third-party assets retain their respective licences and attribution requirements.

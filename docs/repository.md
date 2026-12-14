# Repository structure and ownership

Keep the three application boundaries at the repository root. Moving them into
an `apps/` wrapper would break existing repository-relative model paths without
adding a current runtime benefit.

| Location | Owns | Does not own |
| --- | --- | --- |
| `frontend/src/app` | Page composition, layout and styles | Energy scheduling logic |
| `frontend/src/lib` | Browser API client | Secrets or measurement files |
| `frontend/src/types` | TypeScript response types | Authoritative input validation |
| `backend/app/api/v1` | HTTP routes and status mapping | Numerical modelling |
| `backend/app/schemas` | Bounded API input validation | Dataset cleaning |
| `backend/app/services` | Engine adapters and bounded run storage | Frontend presentation |
| `engine/src/grid_accord` | Forecasts, simulations and optimisation | HTTP/UI concerns |
| `engine/tests`, `backend/tests` | Behaviour and constraint tests | Generated results |
| `scripts` | Reproducible executable entry points | Reusable UI code |
| `scripts/data` | Download, conversion, validation and audits | Operational campus claims |
| `configs` | Versioned scenario inputs and dataset selection | Secrets |
| `data/datasets` | Licensed snapshots, manifests and attribution | Transient training outputs |
| `data/reports` | Compact reviewed experiment evidence | Arbitrary user run history |
| `docs` | Setup, architecture and methodology | Private credentials |
| `deployment/huggingface` | Static Space metadata and dashboard iframe | Independent compute or private configuration |
| `Dockerfile`, `render.yaml` | Alternative container deployment recipe | Proof of a tested container build |
| `submission` | Draft narrative, recording script and release checks | Unverified organiser rules |

The engine currently loads some modules through repository-relative adapters.
Run it from a checkout; it is not yet published as an independently installable
Python distribution. Preserve paths until packaging and imports are migrated
and checked together.

## Tracked versus local

Track source, configuration, lockfiles, provenance, compact reports and maintained
documentation. Parquet snapshots use Git LFS. Ignore `.venv`, `node_modules`,
`.next`, caches, secrets, local run output and generated prediction tables.

`data/raw`, `data/interim` and `data/processed` retain placeholders because their
contents are local. Other empty scaffold folders have been removed; create a
folder with its first real implementation, rather than documenting planned code
as implemented. Submission assets follow the same rule.

`.impeccable` and `.stitch` hold development-only design records. `PRODUCT.md` and
`DESIGN.md` remain at the root for tooling discovery. They are not public runtime
assets. UI changes follow the user's paired Stitch/Impeccable workflow; this
structural maintenance does not change the interface.

## Naming and units

Python uses snake_case and TypeScript uses its existing component conventions.
Use explicit units in numerical fields (`_kw`, `_kwh`, `_hours`) and preserve
source units in raw schemas. Preserve measured/synthetic distinctions in reports.
Keep entry commands in `scripts/README.md` and link methodology through `docs/README.md`.

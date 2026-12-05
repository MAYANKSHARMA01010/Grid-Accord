# Grid Accord research API

Run from the repository root:

```sh
.venv/bin/python -m pip install -r backend/requirements-dev.txt
.venv/bin/python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
```

Interactive API documentation: http://127.0.0.1:8000/docs

## Endpoints

| Method | Path | Purpose |
| --- | --- | --- |
| GET | `/api/v1/health` | Process health, not a dataset/model readiness guarantee |
| GET | `/api/v1/scenarios` | Two built-in synthetic scenarios |
| POST | `/api/v1/runs` | Execute a validated engine request synchronously |
| GET | `/api/v1/runs/{id}` | Retrieve a recent in-memory result |
| GET | `/api/v1/reports` | List committed experiment reports |
| GET | `/api/v1/reports/{id}` | Read one allowlisted report |

Minimal optimiser request:

```json
{"scenario_id":"shared_network","policy":"optimised"}
```

Policies are `baseline` (requires `three_buildings`), `independent`, `coordinated`,
`optimised`, `rolling`, and `fixed`. Non-baseline policies require
`shared_network`. An optional `scenario` object may override the shared-network
scenario using the documented schema. Rolling/fixed requests must supply both
`forecast_pv_kw` and `actual_pv_kw`, matching the horizon. Their current adapter
supports PV only at the battery building; other PV is rejected rather than lost.

Responses include a run ID, input scenario and PV arrays, policy-specific engine
result, interval timeline and interpretation warnings. Values are simulation
outputs, not live sensor readings. Optimised runs use perfect future knowledge;
rolling execution still assumes ideal interval-average feedback.

## Validation and resource limits

Inputs forbid unknown fields and nonfinite numbers. Validation covers unique IDs,
booking windows, array lengths, battery bounds and building/site budgets. The
prototype accepts up to 6 buildings, 24 vehicles and 96 fifteen-minute intervals;
individual power/energy inputs are bounded at 1,000,000. These are API limits,
not certified electrical design limits. Input errors return 422, unknown results
return 404, and a second concurrent simulation returns 409.

Only one simulation executes per app instance. Up to 20 recent records are kept;
oldest records are evicted. Storage is not durable and resets on restart. Use one
server worker for consistent run lookup. Solver calls are synchronous and can be
slow; there is no job queue, cancellation, authentication, rate limiting or
production timeout manager. This is a localhost research service, not a publicly
deployable control backend. It never writes user-supplied paths or changes source
datasets. Report names are fixed allowlisted keys.

## Checks

```sh
.venv/bin/python -m unittest discover -s backend/tests -v
.venv/bin/python -m unittest discover -s engine/tests -v
```

Tests exercise live ASGI routes, schema errors, rolling execution, result
retrieval/eviction and exclusive execution. A real Uvicorn HTTP health/optimiser
smoke test was also run during implementation.

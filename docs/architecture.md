# Implemented architecture

```mermaid
flowchart TD
    HF[Hugging Face static mirror] --> UI[Next.js dashboard on Vercel]
    UI --> Proxy[Same-origin API proxy]
    Proxy --> Routes[FastAPI routes and Pydantic validation]
    Routes --> Service[Single-execution run service]
    Service --> Engine[Python simulation and MILP engine]
    Engine --> Service
    Service --> Memory[20 recent in-memory run records]
    Service --> DB[Neon Postgres: latest 200 run records]
    Guard[Published-input allowlist and request limiter] --> Service
    Reports[Committed evaluation reports] --> Routes
    Scenarios[Versioned synthetic scenarios] --> Service
    Data[Independent Parquet datasets] --> Scripts[Audit and experiment scripts]
    Scripts --> Reports
    Scripts --> Predictions[Local generated predictions]
```

## Interactive request path

The browser selects a scenario and compatible policy. `frontend/src/lib/api.ts`
requests `/api/v1`; Next.js forwards to the configured backend (Render for the
hosted demo, loopback for local development). The backend validates
inputs, rejects a concurrent solve with HTTP 409 and invokes the relevant engine.
A successful response contains input assumptions, warnings, result timeline,
vehicle outcomes and a run ID. The service retains at most 20 records in memory
and, when configured, the latest 200 records in Postgres. Hosted mode accepts
only published inputs, limits run requests to 40/minute per instance, and caches
identical computations while issuing a new stored run ID.
The frontend derives presentation values from the response and can download it.

## Component boundaries

- `backend/app/api/v1/routes.py`: endpoint definitions and HTTP errors.
- `backend/app/schemas/simulation.py`: finite, bounded inputs and relationships.
- `backend/app/services/simulation.py`: repository-based adapters, allowlisted
  reports/scenarios, exclusive execution, result caching and storage orchestration.
- `backend/app/services/demo.py`: published-input allowlist and request limiter.
- `backend/app/services/storage.py`: parameterised Postgres run persistence.
- `engine/src/grid_accord/simulation`: independent baseline, shared-network
  heuristics and forecast-driven rolling execution.
- `engine/src/grid_accord/optimization/scheduler.py`: two-stage MILP benchmark.
- `engine/src/grid_accord/forecasting/day_ahead.py`: independent day-ahead forecasts.
- `scripts`: repeatable runs, data validation and local demo lifecycle.

## Two data paths

Interactive synthetic runs use committed scenario inputs, not the entire raw
measurement collection. Solar-shape demo cases load input arrays from the
committed rolling report. Regenerating forecasts, audits and solar replay reports
requires the relevant Parquet measurements. Those offline scripts write compact
reports and ignored prediction artifacts.

Feeder, solar and EV datasets remain independent. Feeder net power is evaluated
separately and is not a pure-demand input added to solar. Synthetic EV bookings
are explicit scenario assumptions, not inferred driver records.

## Model and deployment boundary

The shared network is a capacity-constrained lossless bus, with EV/battery
conversion efficiency. It does not simulate AC voltage, protection or wiring.
Perfect-information schedules and forecast-driven execution have separate methods
and labels. Rolling execution assumes ideal interval-average feedback.

The API runs synchronously with process-local locks, cache and rate limiting.
Use one worker. Postgres persists completed records; it is not a job queue.
There is no per-user authentication or equipment interface. Both local research
mode and a bounded hosted demo are available. See [deployment](deployment.md)
for provider settings and [release checks](../submission/release-checklist.md).

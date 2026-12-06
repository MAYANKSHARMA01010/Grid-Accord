# Implemented architecture

```mermaid
flowchart TD
    UI[Next.js dashboard] --> Proxy[Same-origin API proxy]
    Proxy --> Routes[FastAPI routes and Pydantic validation]
    Routes --> Service[Single-execution run service]
    Service --> Engine[Python simulation and MILP engine]
    Engine --> Service
    Service --> Memory[Bounded in-memory run records]
    Reports[Committed evaluation reports] --> Routes
    Scenarios[Versioned synthetic scenarios] --> Service
    Data[Independent Parquet datasets] --> Scripts[Audit and experiment scripts]
    Scripts --> Reports
    Scripts --> Predictions[Local generated predictions]
```

## Interactive request path

The browser selects a scenario and compatible policy. `frontend/src/lib/api.ts`
requests `/api/v1`; Next.js forwards to the local backend. The backend validates
inputs, rejects a concurrent solve with HTTP 409 and invokes the relevant engine.
A successful response contains input assumptions, warnings, result timeline,
vehicle outcomes and a run ID. The service retains at most 20 records in memory.
The frontend derives presentation values from the response and can download it.

## Component boundaries

- `backend/app/api/v1/routes.py`: endpoint definitions and HTTP errors.
- `backend/app/schemas/simulation.py`: finite, bounded inputs and relationships.
- `backend/app/services/simulation.py`: repository-based adapters, allowlisted
  reports/scenarios, exclusive execution and temporary storage.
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

The API runs synchronously, with process-local storage and locks. Use one worker.
There is no production authentication, persistent job service or equipment
interface. The current supported deployment is a local research demo. See the
[release checklist](../submission/release-checklist.md) for public-hosting work.

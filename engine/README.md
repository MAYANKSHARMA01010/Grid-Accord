# Energy engine

Framework-independent Python modelling code lives under `src/grid_accord`.
Modules currently run from the repository checkout through experiment scripts
and backend adapters; no standalone Python package is published.

| Module | Implemented responsibility | Method guide |
| --- | --- | --- |
| `simulation/baseline.py` | Independent fixed-budget charging baseline | [Baseline](../docs/simulation-baseline.md) |
| `simulation/shared_network.py` | Shared bus and charging heuristics | [Shared network](../docs/shared-network.md) |
| `optimization/scheduler.py` | Perfect-information two-stage MILP | [Optimisation](../docs/optimisation.md) |
| `forecasting/day_ahead.py` | Lag/calendar forecasts and evaluation | [Forecasting](../docs/forecasting.md) |
| `simulation/rolling.py` | Fixed versus receding-horizon control | [Rolling control](../docs/rolling-control.md) |

## Run and verify

From the repository root, after installing `requirements-dev.txt`:

```sh
.venv/bin/python -m unittest discover -s engine/tests -v
.venv/bin/python scripts/run_optimisation.py
```

Forecasting and rolling report regeneration additionally require the appropriate
Git LFS datasets. See [setup](../docs/setup.md) and [script inventory](../scripts/README.md).

Preserve equal physical resources and comparable storage endpoints. Keep
perfect-information and forecast-driven results distinct. Existing tests check
physical bounds, energy balances, deadlines and future-information leakage.
Operational charger control, AC power flow, fairness objectives and live demand
forecast integration are outside the implemented scope.

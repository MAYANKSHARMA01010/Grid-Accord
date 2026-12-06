# Optimisation benchmark

Install `engine/requirements.txt` into the environment, then run:

```sh
.venv/bin/python scripts/run_optimisation.py
.venv/bin/python -m unittest discover -s engine/tests -v
```

The runner defines four synthetic cases before solving: reference, EV3 departing
one hour earlier, solar reduced to 20%, and all requested vehicle energies raised
to 60 kWh. Inputs and outcomes are saved in
`data/reports/optimisation_comparison.json`. None is a measured campus replay.

## Model

SciPy's MILP solver chooses vehicle charging power and binary charger occupancy,
battery charging/discharging modes, storage energy, PV curtailment and grid
import/export modes. It enforces arrival/departure windows, vehicle and charger
power limits, simultaneous charger counts, signed branch capacities, grid import
and export limits, storage reserves, battery conversion efficiencies and
interval energy balance. Terminal battery energy equals initial energy.

Two lexicographic solves first minimise total unmet battery energy, then minimise
grid imports within 1e-7 kWh of the first objective. This is not a guarantee of
maximum number of fully served vehicles, equal treatment or driver fairness.
There is no monetary tariff objective. An infeasible base electrical demand
raises an error; vehicle requests can remain unmet.

This is a **perfect-information benchmark**: future solar, demand and bookings
are known. Its results cannot be presented as performance under realistic
forecast errors. The shared network remains a lossless bus/branch-capacity model,
not an AC power-flow, cable-loss, voltage or protection study.

## Results

| Synthetic case | Heuristic grid imports (kWh) | MILP grid imports (kWh) | Vehicles ready: heuristic / MILP |
| --- | --- | --- | --- |
| Reference | 249.560 | 248.000 | 6 / 6 |
| Early departure | 244.893 | 243.333 | 5 / 5 |
| Low solar | 344.000 | 344.000 | 6 / 6 |
| High energy requests | 340.250 independent; 371.000 coordinated | 371.000 | 0 / 0 |

The reference reduction is 1.56 kWh (about 0.63% of baseline imports), mainly
avoiding battery conversion losses. No benefit is shown for low solar. In the
high-request case, higher imports accompany additional energy delivered; do not
label this an energy-saving comparison. Inspect per-vehicle shortfalls as well as
ready counts. The runner records whether battery endpoints are comparable.

Both heuristics and the optimiser use identical physical assets. Fixed local
import budgets are a baseline control policy, not different physical branches.
The optimiser can coordinate capacity across that same network. No arbitrary
transmission routes or delivery of individual electrons are claimed.

Forecast-based rolling control and a dashboard are now implemented separately.
Remaining work includes broader stress evaluation, realistic input availability
and fairness objectives.

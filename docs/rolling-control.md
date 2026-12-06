# Forecast-driven rolling control experiment

Run `.venv/bin/python scripts/run_rolling_control.py`, then
`.venv/bin/python -m unittest discover -s engine/tests -v`.

## What is connected

The 2024 validation period selects among same-time-yesterday and ridge with four
alpha values, using MAE for MPV system 1a. Yesterday is selected. Coefficients,
where applicable, are refitted only before 2025. Forecasts are issued at source-
clock midnight and remain frozen during the day. A rolling controller resolves
the remaining horizon every 15 minutes with remaining EV needs and observed
battery state. It executes only the first planned interval. The fixed comparator
plans once. Both use the same physical scenario and execution safety mechanism.
No future actual PV enters either optimisation problem.

PV from four declared 2025 dates is scaled as source watts / assumed 600 W
reference * assumed 60 kW. This is a hypothetical installation profile, not a
verified rooftop model. Source-clock 08:00-16:00 is mapped to a synthetic scenario
clock without joining it to UTC feeder measurements. Base building loads and EV
bookings remain synthetic and known; electricity-demand forecasts are not yet
integrated. This is not a measured Garching installation or field experiment.

## Execution assumptions

The simulator receives actual interval-average PV to enforce power limits during
execution. This is ideal, zero-latency feedback; it does not demonstrate safety
against sub-interval fluctuations, delayed telemetry or physical failures. It
can reduce planned battery charging and EV power, curtail excess solar, and
protect battery reserves. Essential-load infeasibility raises an error.
Charging reductions are deterministic (reverse vehicle order), not a fairness
policy. The controller does not yet learn intraday forecast corrections.

The MILP now accepts an explicit terminal battery-energy target. Every rolling
plan starts at realised energy and targets the original 5 kWh endpoint. Original
perfect-information scenarios still default to their initial-energy endpoint.
All reported pairs finish at 5 kWh. The network remains lossless except for
battery/EV conversion losses; no AC power-flow or protection guarantee is made.

## Realised results in the synthetic campus

| Source date | EVs ready, fixed / rolling | Grid imports kWh, fixed / rolling |
| --- | --- | --- |
| 2025-01-15 | 4 / 6 | 353.366 / 358.064 |
| 2025-04-15 | 6 / 6 | 219.953 / 217.288 |
| 2025-07-15 | 6 / 6 | 209.916 / 210.378 |
| 2025-10-15 | 4 / 6 | 288.639 / 292.624 |

Higher imports in January and October accompany additional charging delivered;
do not describe these as energy savings. July shows a small import regression.
April shows a reduction at equivalent charging service. Four dates are a limited
functional experiment, not a representative annual study or confidence estimate.

`data/reports/rolling_control.json` includes forecast/actual inputs, model
selection, per-vehicle shortfalls, safety reductions and battery endpoints.
Tests cover execution energy balance, reserve protection, deadline cutoffs and
invariance of the first action to changes in unseen future actual solar.

The engine is now exposed through the API and dashboard. Remaining work includes
broader evaluation, realistic telemetry availability, forecast updates, fairness
and robust control.

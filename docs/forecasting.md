# Real-data forecasting benchmark

Install `engine/requirements.txt`; fetch LFS datasets first. Run:

```sh
.venv/bin/python scripts/run_forecasting.py
.venv/bin/python -m unittest discover -s engine/tests -v
```

## Protocol

At midnight on each source clock, forecast the next 96 fifteen-minute interval
averages. Features use values 96, 192 and 672 intervals earlier plus calendar
cycles. Even for the last target of the day, each lagged input interval ends no
later than issue time. Immediate reporting of the interval ending at midnight is
an idealised availability assumption, not a verified production feed.

Standardise features on fitting data only. Choose ridge alpha from 0.1, 1, 10,
100 on validation MAE, refit using train plus validation, then freeze coefficients
for the test. Each new forecast day can use previously observed test-day history;
this is daily rolling issuance, not forecasting an entire year on January 1.

Electricity: feeders 45, 117, 68, selected previously on training coverage. Train
before January 2024; validate January-March 2024; test April 2024-March 2025, on
UTC. Mask incomplete/nonfinite power intervals before forming targets and lags.
Solar: five systems, train January-September 2024, validate October-December
2024, test all 2025, on the unresolved source-native clock. Nonnegative ridge
predictions are clipped at zero; measurements are not clipped.

Evaluate every model on identical finite-target and finite-input rows. No test
values are imputed. Report scored and candidate row counts, monthly performance,
MAE, RMSE and bias. No weather, contemporaneous target-day observations or
cross-site joins are used.

## Held-out results

| Series | Yesterday MAE | Ridge MAE | Unit |
| --- | --- | --- | --- |
| Feeder 45 | 11.423 | 9.863 | kW |
| Feeder 117 | 6.491 | 5.781 | kW |
| Feeder 68 | 7.706 | 6.388 | kW |
| Solar 1a | 27.442 | 31.290 | W |
| Solar 1b | 25.213 | 34.266 | W |
| Solar 2a | 21.401 | 25.690 | W |
| Solar 2b | 13.186 | 14.138 | W |
| Solar 1c | 25.830 | 28.808 | W |

Ridge improves feeder MAE by approximately 10.9-17.1% against yesterday. For solar,
yesterday wins MAE on all five systems, while ridge reduces RMSE. Solar models
need further work; do not claim uniform forecasting improvement. Solar metrics
include night intervals and therefore do not describe daytime-only performance.
Model choices for deployment must be made on validation, not these test scores.

Full results and monthly metrics: `data/reports/forecasting_benchmark.json`.
First/last scored-day examples: `data/reports/forecast_examples.csv`.
All test predictions are regenerated locally under the ignored
`data/processed/forecasting/` directory as Parquet.

These are retrospective standalone forecasts, not live campus predictions,
charging savings or results of forecast-based optimisation. The solar clock must
be resolved before any UTC cross-source replay. A validation-selected
solar forecast is now used in the separate [rolling-control experiment](rolling-control.md),
which measures realised service under forecast errors.

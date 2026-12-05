# Dataset audit: first modelling inputs

This report profiles the committed, validated snapshots. No source observations
were changed, imputed or clipped. Machine-readable outputs live in `data/reports`;
`configs/data_selection.json` defines the proposed first forecasting experiments.

## Electricity measurements

- 200 feeders, 14,035,200 fifteen-minute intervals.
- 51,344 missing/nonfinite target values (0.366%).
- 141,618 bins lack complete finite power coverage (1.009%).
- 1,158,890 negative net-power observations. Retain their sign; do not treat net feeder power as isolated building demand.

Initial candidates are ranked using **training coverage only**, not holdout
accuracy or test quality. They are independent feeder examples, not a verified
connected campus. Full per-feeder results are in `data/reports/feeder_quality.csv`.

| Feeder | Complete train bins | Complete validation bins | Complete test bins |
| --- | --- | --- | --- |
| 45 | 99.970% | 99.851% | 99.983% |
| 117 | 99.966% | 99.977% | 99.946% |
| 68 | 99.962% | 99.920% | 99.957% |

Train ends before 2024-01-01 UTC, validation covers January-March 2024 UTC,
and the test starts 2024-04-01 UTC through the source end. Calendar boundaries
are explicit UTC boundaries, not a claim that they match source-local midnight.
Exclude incomplete/nonfinite scored targets and report excluded coverage. Fit
preprocessing on training data only; never fill evaluation targets using future
observations. Weather is excluded initially until issue/availability times are
verified. The first comparator should be the same time on the previous day.

## Solar measurements

Four tables contain power/device-temperature measurements for five systems over
2024-2025. No missing or negative power cells were found. Some power observations
exceed the documented 600 W nominal inverter rating (for example, system 1b);
this requires source review before using a hard capacity model. Do not silently
clip the recordings to manufacture consistency.

Use the 15-minute power table for the first model. Train January-September 2024,
validate October-December 2024 and test on 2025, all on the original source clock.
Timestamp timezone is unresolved: standalone forecasting is possible, but a
joint UTC campus replay is not yet justified. Device temperature is not a
substitute for a weather forecast available at decision time.

## EV measurements

- 18 sessions and 24,474,687 low-frequency measurement rows.
- 7 sessions have no reported battery capacity.
- 2,763,135 missing SOC readings.
- 1,105 SOC readings outside 0-100%, in VW e-Golf.
- 0 missing three-phase total-power values.
- 567,008 negative three-phase power readings; review their meaning and instrumentation offsets, rather than inferring vehicle-to-grid operation.

Mask invalid SOC in derived analysis, retain the source, and do not invent
missing capacities. A reported battery size does not establish usable capacity
for an exact model year/variant. Recording-window duration is not active charging
duration or a 0-100% charging time. LF timestamp timezone is unresolved; do not
merge it directly with UTC ambient-temperature measurements.

Use these measurements for charging-characteristic calibration. They do not
provide a campus fleet census, driver arrival distribution, departure deadlines,
or observed future travel needs. Those require explicit scenario assumptions.

## Decision for the next step

1. Keep electricity and solar forecasting as separate, chronological benchmarks.
2. Define the three-building network, battery, chargers, bookings and base building
   demand as explicit simulation assumptions. None is established by geographic proximity.
3. Do not add measured net feeder power and separate PV/EV components together:
   the net measurement already includes connected generation and loads.
4. Resolve timestamp conventions before a cross-source replay; keep source-clock
   experiments distinct from any synthetic common-clock simulation.
5. Build an independent-operation baseline before optimising coordination, using
   the same electrical assets and comparable initial/final battery energy.

No forecast accuracy, operating-cost savings or deployment readiness is claimed
by this audit. The software is not an operational campus installation.

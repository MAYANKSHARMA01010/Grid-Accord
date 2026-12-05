# Dataset guide

## Layout

- `data/datasets/feederbw/measurements_15min/feeder_001.parquet` through
  `feeder_200.parquet`: complete source periods at 15-minute resolution.
- `data/datasets/feederbw/feeder_metadata.parquet`: daily installation/customer metadata.
- `data/datasets/feederbw/weather_data.parquet`: original hourly DWD model weather.
- `data/datasets/mpvbench/`: power and device-temperature tables at 5 and 15 minutes.
- `data/datasets/kit_ev/`: charging overview, complete low-frequency charging
  measurements and ambient temperature in original Parquet form.

## Reading a feeder

```python
from pathlib import Path
import pyarrow.parquet as pq

root = Path('data/datasets')
table = pq.read_table(root / 'feederbw/measurements_15min/feeder_001.parquet')
frame = table.to_pandas()
```

`timestamp_utc` identifies the start of a left-closed 15-minute interval. Numerical
measurement columns retain upstream units in their names. `active_power_kW` is
net feeder power, not pure consumption or standalone PV output.

`source_rows` is the number of minute-level source rows in the interval (0-15).
Each `<column>__valid_count` is its number of non-null observations. Interval means
ignore missing measurements. Bins with zero valid observations remain null; means
from incomplete bins must not be treated as full-coverage measurements.

For full coverage, interval energy in kWh can be estimated from mean power in kW
multiplied by 0.25 hours. This is not a substitute for metered energy. Interval
averages do not retain within-interval peaks; original minute-level files remain
available from the cited source.

Weather remains hourly; it is not automatically interpolated or joined. Verify
weather availability at prediction time before using it in forecasting. Daily
installation metadata must be joined using its documented effective dates.

## Solar

`p_watt_*.parquet` holds power in watts and `t_celsius_*.parquet` holds device
(inverter) temperature in degrees Celsius. Columns `1a`, `1b`, `2a`, `2b`, `1c`
refer to five independent small PV systems. `time` retains the source's timezone-
naive timestamp representation. Do not silently label these values UTC.

## EV measurements

Join `ev-charging_lf.parquet` to `charging.parquet` by `charging_uuid`.
`car_battery_size` is nullable; missing values are not imputed. Preserve the
source decimal types and the actual Arrow timestamp schema. In particular, the
field named `timestamp_ns` is stored upstream as `timestamp[us]`, not as an integer
count that should be reparsed as nanoseconds. Ambient temperature uses a separate
UTC-aware timestamp. Review source documentation before aligning these clocks.

The source describes 18 sessions across 16 vehicles. Arrival/departure deadlines,
usable battery capacity for every variant, charging compatibility and future
travel requirements are not complete fleet-operation records in this source.

## Validation

After `git lfs pull` and installing `scripts/data/requirements.txt`, run:

```sh
.venv/bin/python scripts/data/validate_datasets.py
```

The validator checks file hashes and footer schemas, the four MPV table lengths
and regular timestamp cadence, all EV session references, the 200-feeder inventory,
UTC interval cadence and valid-count consistency. Source MD5 checksums are checked
for preserved Zenodo files during preparation; feeder members are verified using
ZIP CRC32. See per-source manifests and `data/datasets/ATTRIBUTION.md`.

## Modelling audit

Run `.venv/bin/python scripts/data/audit_datasets.py` after validation to rebuild
`data/reports`, `configs/data_selection.json` and `docs/data-audit.md`. This profiles
all 200 feeders, all solar tables and the complete EV low-frequency measurement
file without modifying source data. Candidate feeders are selected on training
coverage only. Reports distinguish recording duration from active charging time
and flag unresolved clock semantics and missing vehicle specifications.

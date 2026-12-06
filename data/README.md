# Data

| Folder | Purpose | Git policy |
| --- | --- | --- |
| `raw/` | Unmodified downloaded measurements | Contents ignored |
| `interim/` | Temporary cleaning outputs | Contents ignored |
| `processed/` | Model-ready generated datasets | Contents ignored |
| `datasets/` | Approved Parquet snapshots and provenance | Git LFS measurements, tracked metadata |
| `reports/` | Compact reproducible evaluation results | Tracked after review |

Project-ready Parquet datasets are tracked under `datasets/` with Git LFS; see
[datasets/README.md](datasets/README.md) for exact scope and provenance. Keep credentials and identifiable
user records out of Git. Record source URL, version, measurement dates, licence,
checksum and preprocessing steps when adding a data pipeline. Dataset publication
and measurement dates are different fields.

Sources for the project-ready edition (see manifests for pinned versions):

- FeederBW v1.1: https://zenodo.org/records/19550073 (2023-2025 measurements;
  feeder-level data, not individual campus-building meters).
- MPVBench: https://github.com/KIT-IAI/MPVBench (2024-2025 small-system solar
  measurements; any scaling to commercial rooftops is a modelling assumption).
- KIT EV charging measurements: https://publikationen.bibliothek.kit.edu/1000190660
  (2025 measurements; useful for vehicle charging characteristics).

Audit usable periods and fields before adopting these sources. They describe
separate sites and do not constitute one measured connected campus. Building
links, batteries, bookings and failures must be labelled as simulated unless
supported by site-specific evidence. Never add simulated EV demand twice on top
of historical EV demand already present in a measured load series.

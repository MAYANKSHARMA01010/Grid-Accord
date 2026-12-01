# Project-ready measurements

This directory contains external measurements and derived Parquet tables. The
repository's MIT licence does not replace upstream data licences.

## Included scope

| Dataset | Included | Treatment |
| --- | --- | --- |
| FeederBW v1.1 | All 200 feeder series, daily metadata, hourly weather | Measurements averaged into 15-minute UTC bins; valid counts retained. Metadata converted to Parquet; weather unchanged. |
| MPVBench | All four upstream CSV measurement tables: power and temperature, 5 and 15 minutes | Lossless conversion to Zstandard Parquet; original timestamp semantics retained. |
| KIT EV charging | Complete low-frequency measurements, charging overview and temperature | Original Parquet bytes, verified against upstream MD5 checksums. |

KIT's 22.4 GB high-frequency waveform file and duplicate CSV representations are
intentionally excluded from this project-ready edition. FeederBW minute-level raw
measurements are represented by the derived 15-minute tables rather than copied
as full archives. No fabricated observations or campus-specific wiring are added.

Each dataset has a `manifest.json` with file hashes, row counts, source details
and transformations. Zenodo records preserve licence and citation metadata;
MPVBench includes its upstream licence, README and system documentation.

## Clone and reproduce

Install Git LFS before cloning, or run `git lfs install` followed by `git lfs pull`
in an existing clone. Git stores small pointers for Parquet files and LFS stores
the corresponding binary objects.

To rebuild from official sources:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r scripts/data/requirements.txt
git clone https://github.com/KIT-IAI/MPVBench.git ../MPVBench-source
# Check out the source_commit recorded in mpvbench/manifest.json.
.venv/bin/python scripts/data/prepare_datasets.py --mpv-source ../MPVBench-source
```

Preparing all FeederBW measurements reads about 8.4 GB from the source ZIPs. The
script reads individual members through HTTP byte ranges without keeping those
large ZIP archives on disk. Each member's CRC32 is checked during extraction.

## Interpretation

- FeederBW is aggregated grid flow, not separate building consumption and solar
  generation. Do not add its embedded EV demand or solar contribution twice.
- MPVBench's small PV systems are not measured commercial rooftops. Scaling their
  output must be described as modelling. Original timestamps have no timezone
  attached in the CSV; do not label them UTC without reviewing source semantics.
- KIT provides charging characteristics from a limited vehicle sample; it does
  not establish Garching fleet composition or driver departure requirements.
- Never join independent sites and years as if they described one measured campus.
- A 15-minute mean is an interval average, not an instantaneous maximum.
- `source_rows` and `<measurement>__valid_count` describe feeder-bin coverage.
  Missing intervals remain missing; no gap filling is applied.

Read [the data dictionary](../../docs/datasets.md) before using values in the
engine. Run `.venv/bin/python scripts/data/validate_datasets.py` after fetching
all LFS files to check hashes, coverage and relationships.

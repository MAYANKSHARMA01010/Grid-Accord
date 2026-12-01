# Source attribution and redistribution

## FeederBW v1.1

Manuel Treutlein, Pascal Bothe, Marc Schmidt, Roman Hahn, Oliver Neumann,
Ralf Mikut and Veit Hagenmeyer. *Real-world energy data of 200 feeders from
low-voltage grids with metadata in Germany over two years*. Version v1.1.
Netze BW / Karlsruhe Institute of Technology. https://doi.org/10.5281/zenodo.19550073

Licence: [Creative Commons Attribution 4.0 International](https://creativecommons.org/licenses/by/4.0/).
The feeder measurements here are modified: 15-minute interval means and valid
counts replace the original minute-level readings. Metadata is converted to
Parquet and hourly weather is preserved. See `feederbw/manifest.json` for details.
Corresponding paper: https://www.nature.com/articles/s41597-026-08152-9

## KIT EV charging measurements

Sebastian Beichter and co-authors. *Open-source data set for characterizing the
charging behavior of electric vehicles*. https://doi.org/10.5281/zenodo.17866847

Licence: [Creative Commons Attribution 4.0 International](https://creativecommons.org/licenses/by/4.0/).
The complete low-frequency measurements, charging overview and temperature
Parquet files are unmodified. High-frequency waveforms and equivalent CSV files
are not included. Full creator details are preserved in `kit_ev/source_record.json`.

## MPVBench

Karlsruhe Institute of Technology, Institute for Automation and Applied
Informatics. https://github.com/KIT-IAI/MPVBench

The original BSD 2-Clause licence is included at `mpvbench/LICENSE`. Source
measurements are converted from CSV to Parquet without changing observed values.
Timestamp storage is promoted from seconds to milliseconds where required by
Parquet, without timezone conversion or changes to represented times. Original
source documentation, contributor information and citation recommendations are
included in `mpvbench/SOURCE_README.md` (documentation whitespace is normalised
and reference images link to the pinned source commit); the exact source commit is in its manifest.

These datasets describe independent measurement sites and do not establish a
measured Garching campus, physical connections, or an institutional endorsement.

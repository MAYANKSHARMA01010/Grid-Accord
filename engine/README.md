# Energy engine

Framework-independent Python modules under `src/grid_accord`:

- `data`: dataset loading, quality checks and preprocessing.
- `forecasting`: baseline and learned forecasts using information available at prediction time.
- `optimization`: charging, storage and permitted sharing decisions.
- `simulation`: time progression, events and physical-state updates.
- `evaluation`: baseline comparisons, feasibility checks and metrics.

Keep experiments reproducible using versioned scenario configuration, dataset
provenance and random seeds. Compare equal assets and equivalent battery starting
and ending energy. Identify hindsight-based schedules separately from forecasts.

Package metadata and dependencies will be introduced with the first executable
engine implementation.

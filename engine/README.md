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

## Implemented prototypes

The independent baseline and shared-network heuristics are runnable simulations.
A perfect-information mixed-integer scheduler now provides an optimisation
benchmark. See [the solver guide](../docs/optimisation.md) for commands, synthetic
stress scenarios and limitations. This does not yet implement forecasting or an
operational control service.

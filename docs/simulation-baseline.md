# Independent charging baseline

Run from the repository root (standard-library Python only):

```sh
python3 engine/src/grid_accord/simulation/baseline.py
python3 -m unittest discover -s engine/tests -v
```

The scenario is `configs/scenarios/three_buildings.json`; the reproducible result
is `data/reports/independent_baseline.json`. This is an eight-hour, 15-minute-step
synthetic scenario with three buildings, two chargers per building and six EVs.
All capacities, demands, requests and 90% charging efficiency are assumptions,
not measured Garching values or manufacturer-certified vehicle parameters.

Each building has a fixed 20 kW import budget. Fixed building loads consume part
of that budget; remaining power serves EVs in arrival order with vehicle-ID tie
breaking. At most two vehicles occupy chargers per interval. Charging stops at
the requested energy or departure boundary. Slots cannot be subdivided; replacing
a completed booking within the same interval is outside this baseline policy.

The 60 kW shared supply limit is enforced by the sum of the fixed import budgets.
Building base loads are always served. Battery-side energy accounts for charging
efficiency; grid energy includes building demand and charging losses.

Result: five of six vehicles meet their energy requests, peak import is 60 kW,
and EV3 has a 2.4 kWh shortfall. This is a simulation result, not a forecast,
field test, or evidence of savings. Grid energy is 365.333 kWh, including building
loads. Comparison with an optimiser must use the same requests, assets and
accounting, and report any additional energy delivered alongside costs.

This first baseline intentionally has no PV, stationary storage, cable losses,
inter-building transfer model, forecasting or tariff optimisation. Those require
explicit extensions and independent checks. The three forecasting candidate
feeders are not treated as these three buildings. No cross-source timestamps
are joined. The next engine stage should define shared-network physics and add
solar/storage to both baseline and coordinated cases before comparing sharing.

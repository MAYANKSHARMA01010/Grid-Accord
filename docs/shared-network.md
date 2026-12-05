# Shared-network planning prototype

Run `python3 engine/src/grid_accord/simulation/shared_network.py` and
`python3 -m unittest discover -s engine/tests -v` from the repository root.

Both policies use the same synthetic configuration in
`configs/scenarios/shared_network.json`: three buildings, six chargers, six EVs,
a 60 kW grid supply, a 30 kW export limit, 60 kW bidirectional building branches,
solar at building B, and a 25 kWh stationary battery. Solar is an intentionally
simple eight-slot 60 kW pulse, not a measured solar profile. Battery initial and
reserve energy are 5 kWh; charge/discharge efficiency is 95% each way.

Independent control uses fixed local import budgets and first-come EV charging.
Coordinated control uses shared capacity and earliest-departure priority. These
are heuristics, not an optimal solver. Solar exports naturally serve other loads
on the common bus in either policy; coordination does not create energy or
control the physical destination of individual electrons. The comparison keeps
identical assets and checks equal terminal battery energy.

The model balances energy at a lossless common bus, including battery and EV
charging losses. It is not a voltage, phase, impedance, cable-loss or protection
study and cannot certify a physical installation. Forecasting is not implemented.

## Observed result

Both policies serve all six EV requests with 249.56 kWh grid imports, a 60 kW
peak and 5 kWh final battery energy in this scenario. Neither improves these
metrics over the other. This is a useful neutral result, not evidence of savings.
The earlier no-solar baseline is not an apples-to-apples savings comparator.

Next: add richer, predeclared stress scenarios and an optimisation solver;
retain neutral or worse outcomes and evaluate service alongside energy use.

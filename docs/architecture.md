# Planned architecture

```text
Measured data + scenario configuration
                |
                v
      Data preparation and forecasting
                |
                v
     Optimisation <-> interval simulation
                |
                v
      Evaluation and experiment results
                |
                v
       FastAPI services and endpoints
                |
                v
         Next.js / React dashboard
```

The backend orchestrates engine operations. The engine must also support scripts
and notebooks without an HTTP server. Deployment configuration belongs in `infra`;
reproducible experiment entry points belong in `scripts`.

Initial scope: a simulated three-building complex, vehicle charging requests,
capacity-limited energy sharing and comparison with independent operation.
Physical wiring, live charger control and an operational campus installation are
not provided by this scaffold.

Future checks should cover energy balance, equipment limits, battery reserves,
charging deadlines, infeasible requests and comparable baseline conditions.

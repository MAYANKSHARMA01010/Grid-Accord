# Grid Accord project submission draft

## Project summary

Grid Accord is a working research prototype for coordinating EV charging, solar generation and stationary battery storage across connected buildings. It compares independent charging budgets, coordinated scheduling and optimisation under the same physical resources, then shows what happens when solar forecasts are wrong. Its dashboard makes both charging service and grid energy visible, so lower imports cannot conceal vehicles leaving undercharged.

## Problem and target setting

A connected building complex may have available solar or electrical capacity in one building while another needs EV charging. Treating each building’s charging budget independently can limit service. Grid Accord targets campuses, business parks and large residential complexes with an existing or engineered shared electrical connection. Energy sharing requires suitable physical infrastructure; the software cannot connect otherwise isolated buildings.

The implemented demonstration uses three synthetic buildings. No specific European campus, Max Planck institute or real installation has been validated as a deployment site.

## Working solution

Users select a scenario and control policy in a Next.js dashboard. A FastAPI service passes validated inputs to a Python simulation engine. The engine allocates charging and battery power in 15-minute intervals while respecting vehicle connection windows, requested energy, charger counts, charging power, battery reserves, branch capacities and site import/export limits. The dashboard displays building balances, interval power, vehicle readiness, terminal battery energy and downloadable run records.

The perfect-information optimiser first minimises total unmet battery energy, then grid imports while preserving the first objective. This objective does not guarantee maximum ready-vehicle count or fairness. The forecast experiment compares a fixed day-ahead plan with a controller that replans the remaining horizon every 15 minutes using realised battery state and remaining EV energy needs. Forecast arrays remain frozen after midnight issuance; future actual solar is not supplied to the planner.

## Architecture

```mermaid
flowchart LR
    A[Versioned Parquet sources] --> B[Quality audit and independent forecasting]
    B --> C[Validation-selected solar forecast]
    S[Synthetic network and EV bookings] --> D[Python simulation and MILP engine]
    C --> D
    D <--> E[FastAPI validation and run records]
    E <--> F[Next.js scenario dashboard]
    F --> G[Vehicle service and energy comparisons]
```

## Data and evaluation

FeederBW provides net feeder power for independent demand-forecast evaluation. MPVBench provides measured solar shapes, including 2024 validation and 2025 testing. KIT EV measurements provide charging-data context and an audited source inventory; the operational EV bookings in the demo are synthetic, not reconstructed fleet records. Project-ready data is versioned as Parquet with Git LFS, provenance, licences and quality reports.

The datasets are independent sites and are not joined into a measured campus. Feeder net power already incorporates downstream activity and is not added as pure building demand alongside solar. Solar timestamps retain unresolved source-native clock semantics. Solar replay scales source power by an assumed 600 W reference to a hypothetical 60 kW installation; this is not a verified rooftop model.

## Demonstrated results

In the reference synthetic scenario, independent and coordinated heuristics each ready 6 of 6 EVs with 249.56 kWh of grid imports. Perfect-information optimisation also readies 6 of 6 with 248.00 kWh. The 1.56 kWh reduction, approximately 0.63%, mainly avoids battery conversion losses. All finish at 5 kWh of stationary battery energy.

Forecast-driven experiments use four predeclared dates and equal 5 kWh battery endpoints:

| Solar source date | EVs ready fixed / rolling | Grid imports fixed / rolling in kWh |
| --- | --- | --- |
| 2025-01-15 | 4/6 versus 6/6 | 353.366 / 358.064 |
| 2025-04-15 | 6/6 versus 6/6 | 219.953 / 217.288 |
| 2025-07-15 | 6/6 versus 6/6 | 209.916 / 210.378 |
| 2025-10-15 | 4/6 versus 6/6 | 288.639 / 292.624 |

January and October show improved charging service accompanied by increased imports. April shows lower imports at equal service; July shows a small regression. Four dates establish functionality, not annual savings or statistical confidence.

Standalone ridge forecasts improve held-out feeder MAE by approximately 11–17% against yesterday persistence. Solar persistence wins MAE on all five systems, so the rolling experiment uses yesterday persistence selected on 2024 validation. We do not claim uniform forecasting improvement.

## Differentiation and feasibility

The prototype makes resource sharing, forecast errors and vehicle service inspectable in one reproducible workflow. It compares policies on the same physical assets and exposes per-vehicle shortfalls instead of claiming savings from aggregate energy alone. These are implemented capabilities, not a claim of research novelty over all prior work.

The prototype is hosted on Vercel with a Render API and Neon run persistence;
a Hugging Face static Space mirrors the dashboard. Hosted inputs are restricted
to published cases. The local workflow includes a reproducible startup command, an HTTP smoke check through the frontend proxy, and engine/API tests. It can demonstrate the mechanism without physical charging hardware. Field use would require site engineering, telemetry integration and equipment interfaces.

## Limitations and next steps

The network is a lossless capacity model, not AC power flow or a voltage/protection study. EV and battery conversion losses are included. Loads and bookings are known synthetic inputs. Execution uses ideal interval-average solar feedback without sensor delay or sub-interval variability. Fairness, unexpected arrivals, online forecast correction and physical equipment control remain future work.

Next steps are broader seasonal evaluation, confirmed timestamp alignment, realistic telemetry availability, fairness objectives, electrical network validation and a supervised pilot at an authorised site. No deployment-scale financial, emissions or safety claims have been measured.

## Project access and evidence

- [Live dashboard](https://grid-accord.vercel.app)
- [Repository](https://github.com/MAYANKSHARMA01010/Grid-Accord)
- [API documentation](https://grid-accord-api.onrender.com/docs)
- [Hugging Face mirror](https://huggingface.co/spaces/Manku69/grid-accord)
- [Judge walkthrough](../docs/demo-guide.md)

Free backend startup may take 50 seconds or more. A final recorded video link
must be supplied by the team; this repository currently provides its script.

- Dataset scope and attribution: `data/datasets/README.md`, `data/datasets/ATTRIBUTION.md`.
- Methods: `docs/forecasting.md`, `docs/optimisation.md`, `docs/rolling-control.md`.
- Results: `data/reports/optimisation_comparison.json`, `data/reports/rolling_control.json`.
- Startup and verification: `frontend/README.md`, `scripts/demo.py`, `scripts/smoke_demo.py`.

## Team preparation notes

Remove this section before pasting into the submission form. Add the exact challenge title, team details, video URL and the live dashboard URL. Confirm official eligibility, required fields, word/file limits, video duration and submission deadline against the actual organiser form. This repository does not contain verified official submission rules; the draft must be fitted to that form before submission.

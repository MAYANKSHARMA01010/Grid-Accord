# Grid Accord dashboard

Next.js / React / TypeScript interface for the research API, available locally and as a hosted demo.

Live dashboard: https://grid-accord.vercel.app

Hosting, API and mirror details: [deployment guide](../docs/deployment.md).
It shows computed results only after successful API requests.

After installing dependencies, start both services from the repository root:

```sh
python3 scripts/demo.py
```

The launcher waits for API and proxy readiness and stops its own services on
Ctrl+C. If a port is occupied it exits without touching the existing service.
Choose alternatives with `--api-port 8012 --web-port 3001`.
Run `python3 scripts/demo.py --smoke` for an isolated startup/check/shutdown cycle.
This checks HTTP delivery and the real engine through the frontend proxy; it is
not a browser layout test. To check already running services, run
`python3 scripts/smoke_demo.py --url http://127.0.0.1:3000`.

For separate terminals, start the backend:

```sh
.venv/bin/python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8011
```

In another terminal:

```sh
cd frontend
npm ci
npm run dev
```

Open http://127.0.0.1:3000. For a production-mode local check, use
`npm run build` followed by `npm start`. `npm run typecheck` checks TypeScript.
Set `GRID_ACCORD_API_URL` before building/starting Next.js to change the default
backend URL (`http://127.0.0.1:8011`). The same-origin `/api/v1` proxy avoids
browser CORS configuration. No credentials are delivered to the browser.

## Workflow

- Choose the reference, early-departure or low-solar synthetic scenario.
- Run a compatible policy or compare all three sequentially.
- Inspect interval power using the keyboard-accessible time slider and exact
  interval table. Building net import/export is to the shared bus, not a
  measurement of energy from a specific neighbouring building.
- Compare EV readiness, grid import and terminal battery energy together.
- Solar-shape scenarios load the four declared 2025 cases from the rolling
  control report and compare fixed versus rolling forecast-driven control.
  Solar shapes are scaled measurements; bookings, network and loads remain
  synthetic, and cross-source clock alignment is unresolved.
- Download the full displayed run JSON, including scenario inputs and warnings.

Changing scenario clears results. Changing policy preserves the displayed run
with its policy label until another successful run. Comparisons share the same
scenario and execute sequentially because the backend accepts one solver at a
time. Failures are recoverable inline; prior results remain labelled. Refreshing
clears browser state. Local backend storage is temporary unless Postgres is
configured; the hosted backend retains the latest 200 records. Saved records do
not automatically restore browser state or provide private user history.

## Scope

The public demo permits published scenarios only, with a request limit and one
concurrent solve. Free Render cold starts can take 50 seconds or more. There is
no per-user authentication or operational campus control. Perfect-information optimisation is a benchmark, not a forecast result.
No generated sample values from the Stitch proposal are used in application
results. The engine remains the authority for physical modelling.

Source Sans 3 is self-hosted through Fontsource. Its SIL Open Font License is
included at `public/licenses/source-sans-3-OFL.txt`.

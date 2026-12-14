# Hosted research demo

## Service boundaries

- Vercel runs the existing Next.js app with root directory `frontend`.
- Render runs the FastAPI backend from the repository root, one worker.
- Neon stores bounded synthetic run records in Postgres when DATABASE_URL is set.
- A Hugging Face Docker Space can run the same published-scenario API as a second
  demonstration endpoint. It is not a trained language model or a production
  failover system.

The user requested these four services. Use free instances only. No measurement
collection needs to be uploaded to run the demo; Docker copies compact committed
reports, scenarios and engine source only.

## Render

Native Python build: `pip install -r backend/requirements.txt`.
Start: `uvicorn backend.app.main:app --host 0.0.0.0 --port $PORT --workers 1`.
Set PYTHON_VERSION=3.12.14, GRID_ACCORD_DEMO_MODE=1, OMP_NUM_THREADS=1,
OPENBLAS_NUM_THREADS=1 and the Neon DATABASE_URL as a secret.
Alternatively use the root Dockerfile and render.yaml blueprint. The container
listens on PORT, default 7860, and runs as an unprivileged user.
Health endpoint: `/api/v1/health`.

## Vercel

Import this repository and set Root Directory to `frontend`. Build uses
`npm run build`. Set GRID_ACCORD_API_URL to the deployed Render HTTPS origin
before deploying. Database credentials belong only on the backend. No browser
bundle receives a database URL. The backend health check is proxied at
`/api/v1/health` on the frontend host.

## Database

PostgresRunStore creates `grid_accord_runs` if absent. It stores complete JSON
run records using parameterised SQL, including only synthetic public-demo inputs
and outputs. It keeps the latest 200 records, independently of the 20-record
in-process cache. Run UUIDs can be retrieved after process restart until retention
evicts them. This is not private per-user history and has no ownership/auth model;
never send personal or sensitive scenario inputs to the public demo.

## Public mode

GRID_ACCORD_DEMO_MODE=1 permits only the exact reference, early-departure,
low-solar and four published solar-shape inputs. Custom inputs are rejected.
The app instance permits 40 run requests/minute globally and one concurrent
solve, and reuses already-computed identical inputs with an explicit warning.
The limiter/cache are process-local; run one worker. This is bounded hobby-demo
protection, not a substitute for a production gateway or distributed job service.
Local research mode remains available without the flag.

Free hosting can sleep, cold-start and exhaust shared quotas. An independent
Space can also sleep. Do not promise availability or silently enable paid tiers.
Verify actual service URLs, health/storage state, the three reference policies,
forecast replay and custom-input rejection after release. Keep a recording as a
presentation fallback.

## Operational status

Provider URLs and deployment verification will be recorded after successful
provisioning. Configuration files alone do not establish a live deployment.

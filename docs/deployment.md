# Hosted research demo

## Service boundaries

- Vercel runs the existing Next.js app with root directory `frontend`.
- Render runs the FastAPI backend from the repository root, one worker.
- Neon stores bounded synthetic run records in Postgres when DATABASE_URL is set.
- A free Hugging Face static Space embeds the same Vercel dashboard using
  `deployment/huggingface`. It is a presentation mirror, not independent compute
  or a trained model. Docker hosting was marked paid on the account, so it was
  not enabled.

The deployed stack uses free plans on all four services. No measurement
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

Free hosting can sleep, cold-start and exhaust shared quotas. Do not promise availability or silently enable paid tiers.
Verify actual service URLs, health/storage state, the three reference policies,
forecast replay and custom-input rejection after release. Keep a recording as a
presentation fallback.

## Operational status

Verified on 14 December 2026:

| Service | Address | Role |
| --- | --- | --- |
| Vercel | https://grid-accord.vercel.app | Public Next.js dashboard and API proxy |
| Render | https://grid-accord-api.onrender.com/docs | FastAPI service and API reference |
| Hugging Face | https://huggingface.co/spaces/Manku69/grid-accord | Static presentation mirror of Vercel |
| Neon | Project `grid-accord`, production branch, database `neondb` | Server-only Postgres run storage |

The deployed API reported `status=ok`, `storage=postgres`, and published-scenario
demo mode. `scripts/smoke_demo.py --url https://grid-accord.vercel.app` passed:
HTML/proxy, three reference policies, fixed/rolling replay, energy balance,
battery endpoint, run retrieval and invalid policy rejection. Custom scenario
inputs returned 422. The browser comparison completed with all three policies
serving 6/6 vehicles; reference grid imports were 249.56, 249.56 and 248.00 kWh.
Neon's table editor showed saved records in `public.grid_accord_runs`.

All selected hosting plans are free. Hugging Face provides no separate compute
or trained model here. Free Render cold starts can delay the first request by
50 seconds or more. These checks establish a working hosted research demo,
not physical equipment operation or guaranteed availability.


## Release and recovery

Vercel and Render are connected to the repository's `main` branch and can
automatically deploy new commits. Inspect provider build and runtime logs when a
release fails. Keep the last working commit available; redeploy a known working
commit through the provider rather than rewriting repository history.

After backend changes, verify the direct health endpoint and then run the smoke
script against Vercel. Confirm `storage=postgres` before claiming persistence.
A local test does not prove cloud connectivity. Keep `DATABASE_URL` in Render's
secret environment and use the pooled Neon connection supported by the adapter.
Do not place secrets in GitHub metadata, screenshots, frontend variables or Space
files. Database errors should be corrected in the provider configuration/logs,
not hidden by silently switching hosted storage to memory.

The Hugging Face mirror is maintained separately: upload the files from
`deployment/huggingface` to the Space when its wrapper or metadata changes.
A GitHub push alone does not synchronise those files. Root Dockerfile and
`render.yaml` provide an alternative deployment recipe; the live Render service
uses native Python. The Docker image has not been build-verified in this session.

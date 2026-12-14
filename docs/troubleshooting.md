# Troubleshooting

## Hosted demo takes time to load

The free Render instance sleeps when idle; its first request can take 50 seconds
or more. Wait for startup, then use Retry if needed. Check the
[API health endpoint](https://grid-accord-api.onrender.com/api/v1/health); the
expected hosted response includes `status: ok` and `storage: postgres`.
The [Vercel dashboard](https://grid-accord.vercel.app) is the primary link if
the Hugging Face iframe is blocked.

## Public request is rejected

HTTP 422 can mean an input differs from the exact published scenarios. Use local
research mode for custom experiments. HTTP 429 means the shared instance has
received 40 run requests in a minute; wait a minute before retrying.

## An API or frontend port is occupied

Choose free ports using `python3 scripts/demo.py --api-port 8012 --web-port 3001`.
The launcher does not kill unrelated processes. If starting services separately,
configure the frontend proxy to match the API port.

## The dashboard reports a failed request

Confirm the backend is running and inspect its terminal output. The default
frontend proxy points to port 8011. Restart Next.js after changing its destination;
production builds capture rewrite configuration. Click Retry after restoring the
backend. Existing displayed results retain their policy labels.

## Another simulation is running

HTTP 409 means the API instance is executing a solve. Wait for it to complete,
then retry. Use a single worker: storage and execution locks are process-local.
The development service has no persistent job queue.

## Python imports or dependencies fail

Use the repository's `.venv` and run commands from the repository root. Install
`requirements-dev.txt` for tests and dataset tools. The engine is currently
checkout-based, not a separately installed package. A missing wheel for a newer
Python version is a reason to choose a compatible interpreter, not to silently
change pinned numerical dependencies.

If Python reports `No module named pip`, the environment may have been created by
uv. Use `uv pip install --python .venv/bin/python -r requirements-dev.txt`, or run
`.venv/bin/python -m ensurepip` before the pip-based installation command.

## A Parquet reader reports invalid magic bytes

Check whether the file is a Git LFS pointer instead of downloaded data. Install
Git LFS, run `git lfs pull`, then run the dataset validator. The lightweight demo
can run without these measurements, but audit and forecast regeneration cannot.

## TypeScript declarations are missing

Run `npm --prefix frontend ci`, then `npm --prefix frontend run build` before
`npm --prefix frontend run typecheck` on a clean checkout. Next.js generates the
route declaration files. Its generated `next-env.d.ts` may switch between dev and
production paths; inspect and avoid committing incidental command-only changes.

## Results do not show an energy reduction

Check vehicle service and battery endpoints. Serving more EV energy can increase
grid imports. The July solar case also has a small regression at equal service.
These outcomes are part of the evaluation, not a frontend failure. See
[rolling-control methods](rolling-control.md).

## Run record is missing

The hosted database retains the latest 200 records; memory-only local runs retain
20 and reset on restart. Download important run JSON before retention evicts it.
A database connection error needs investigation in Render logs and Neon; keep the
server-only connection secret configured. Neon pooled connections require the
statement timeout to be set inside a transaction, as implemented by the adapter.

## Can this control real chargers?

No equipment interface is implemented. The bounded public demo demonstrates
software simulations, not a certified campus controller. See
[deployment limitations](deployment.md) before extending public access.

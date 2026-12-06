# Scripts

Reserved for dataset preparation, reproducible experiment runners and developer
utilities. Document commands and prerequisites alongside implemented scripts.

## Local demo

`python3 scripts/demo.py` starts the API and Next.js development server on
loopback only. Dependencies must already be installed. `--smoke` verifies the
HTTP page, frontend API proxy, reference policies, solar replay controllers,
bus balance, run retrieval and invalid-input rejection, then stops the services.
Use `--api-port` and `--web-port` to avoid existing services. The launcher never
installs dependencies or terminates unrelated processes.

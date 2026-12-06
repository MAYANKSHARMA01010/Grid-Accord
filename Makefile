PYTHON ?= .venv/bin/python
NPM ?= npm

.PHONY: help install demo smoke test typecheck build docs check forecast optimise rolling
help:
	@echo "install   Install Python development and locked frontend dependencies"
	@echo "demo      Start the local API and dashboard"
	@echo "smoke     Start, verify through the frontend proxy, then stop"
	@echo "check     Run tests, TypeScript, production build and documentation checks"
	@echo "test      Run engine and API tests"
	@echo "docs      Check local Markdown links"
	@echo "forecast / optimise / rolling   Regenerate experiment reports"

install:
	$(PYTHON) -m pip install -r requirements-dev.txt
	$(NPM) --prefix frontend ci

demo:
	$(PYTHON) scripts/demo.py

smoke:
	$(PYTHON) scripts/demo.py --smoke

test:
	$(PYTHON) -m unittest discover -s engine/tests -v
	$(PYTHON) -m unittest discover -s backend/tests -v

typecheck:
	$(NPM) --prefix frontend run typecheck

build:
	$(NPM) --prefix frontend run build

docs:
	$(PYTHON) scripts/check_docs.py

# Build first: Next.js generates declarations needed by a clean TypeScript check.
check: test build typecheck docs

forecast:
	$(PYTHON) scripts/run_forecasting.py

optimise:
	$(PYTHON) scripts/run_optimisation.py

rolling:
	$(PYTHON) scripts/run_rolling_control.py

# sk-ta-perf: load tests. `make help` lists the targets. Load runs are manual; make ci is static only.
.DEFAULT_GOAL := help
.PHONY: help setup lint typecheck test check-scripts load ci

UV ?= uv
STAGE ?= local
TARGET_URL ?= http://127.0.0.1:14100
K6_IMAGE ?= grafana/k6:2.4.0

help: ## List targets
	@grep -E '^[a-z-]+:.*## ' $(MAKEFILE_LIST) | awk -F':.*## ' '{printf "  %-14s %s\n", $$1, $$2}'

setup: ## Install dependencies
	$(UV) sync

lint: ## ruff
	$(UV) run ruff check .
	$(UV) run ruff format --check .

typecheck: ## mypy
	$(UV) run mypy

test: ## Threshold files and argument building
	$(UV) run pytest

check-scripts: ## Static checks of the load scripts (no load is generated)
	@mkdir -p results && $(UV) run python -c "import json; from sk_ta_perf.thresholds import load, k6_options; open('results/k6-options.json','w').write(json.dumps(k6_options(load('ci'))))"
	docker run --rm -v "$(CURDIR):/work" -w /work/k6 $(K6_IMAGE) inspect notes.js >/dev/null && echo "k6 script ok"
	$(UV) run python -m py_compile locust/locustfile.py && echo "locust file ok"

load: ## (manual) Run the load for STAGE against TARGET_URL with thresholds/<STAGE>.json; prod is off unless enabled
	@$(UV) run python -c "import sys; from sk_ta_perf.thresholds import load; sys.exit(0 if load('$(STAGE)').enabled else 'load tests are disabled for $(STAGE)')"
	@mkdir -p results
	$(UV) run python -c "import json; from sk_ta_perf.thresholds import load, k6_options; open('results/k6-options.json','w').write(json.dumps(k6_options(load('$(STAGE)'))))"
	docker run --rm --network host -e TARGET_URL=$(TARGET_URL) -v "$(CURDIR):/work" -w /work/k6 $(K6_IMAGE) run notes.js
	$(UV) run locust -f locust/locustfile.py --host $(TARGET_URL) $$($(UV) run python -c "from sk_ta_perf.thresholds import load, locust_args; print(' '.join(locust_args(load('$(STAGE)'))))") --csv results/locust

ci: setup lint typecheck test check-scripts ## What the PR pipeline runs (no load)

# AI Solutions Engineering — common commands.
# Run `make help` for the list.

.DEFAULT_GOAL := help
PYTHON := python

.PHONY: help install install-all test test-int lint fmt typecheck eval demo clean bootstrap

help: ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) \
		| awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-14s\033[0m %s\n", $$1, $$2}'

install: ## Install core deps + dev tools (editable)
	$(PYTHON) -m pip install -e ".[dev]"

install-all: ## Install every optional dependency group
	$(PYTHON) -m pip install -e ".[providers,retrieval,loaders,evals,observability,demos,dev]"

test: ## Run unit tests
	$(PYTHON) -m pytest tests/unit -q

test-int: ## Run integration tests (hits live providers — needs .env)
	$(PYTHON) -m pytest tests/integration -q -m integration

lint: ## Lint with ruff
	$(PYTHON) -m ruff check lib patterns evals

fmt: ## Auto-format with ruff
	$(PYTHON) -m ruff format lib patterns evals
	$(PYTHON) -m ruff check --fix lib patterns evals

typecheck: ## Static type check with mypy
	$(PYTHON) -m mypy lib

eval: ## Run the default eval suite
	$(PYTHON) -m evals.framework.run --suite default

demo: ## Launch the Streamlit chat demo
	streamlit run demos/streamlit-chat/app.py

bootstrap: ## Scaffold a new client engagement (NAME=acme make bootstrap)
	bash scripts/bootstrap-client-project.sh $(NAME)

clean: ## Remove caches and build artifacts
	@find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	@rm -rf .pytest_cache .ruff_cache .mypy_cache build dist *.egg-info

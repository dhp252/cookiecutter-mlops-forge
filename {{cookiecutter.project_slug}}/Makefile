.PHONY: help clean clean-env style test dist dev serve

.DEFAULT_GOAL := help

VENV_BIN := .venv/bin
PYTEST := $(VENV_BIN)/pytest
PRE_COMMIT := $(VENV_BIN)/pre-commit
PIP := $(VENV_BIN)/pip
RUFF := $(VENV_BIN)/ruff
UV := $(HOME)/.local/bin/uv

define BROWSER_PYSCRIPT
import os, webbrowser, sys
from urllib.request import pathname2url
webbrowser.open("file://" + pathname2url(os.path.abspath(sys.argv[1])))
endef
export BROWSER_PYSCRIPT

define PRINT_HELP_PYSCRIPT
import re, sys
for line in sys.stdin:
	match = re.match(r'^([a-zA-Z_-]+):.*?## (.*)$$', line)
	if match:
		target, help = match.groups()
		print("%-20s %s" % (target, help))
endef
export PRINT_HELP_PYSCRIPT

BROWSER := python -c "$$BROWSER_PYSCRIPT"

help: ## show this help message
	@python -c "$$PRINT_HELP_PYSCRIPT" < $(MAKEFILE_LIST)

clean: ## remove all build, test, coverage and Python artifacts
	@$(MAKE) clean-build clean-pyc clean-test

## remove build artifacts
clean-build:
	rm -rf build/
	rm -rf dist/
	rm -rf .eggs/
	find . -name '*.egg-info' -exec rm -rf {} +
	find . -name '*.egg' -exec rm -rf {} +

## remove Python file artifacts
clean-pyc:
	find . -name '*.pyc' -exec rm -f {} +
	find . -name '*.pyo' -exec rm -f {} +
	find . -name '*~' -exec rm -f {} +
	find . -name '__pycache__' -exec rm -rf {} +

## remove test and coverage artifacts
clean-test:
	rm -rf .tox/
	rm -f .coverage
	rm -rf htmlcov/
	rm -rf .pytest_cache

clean-env: ## remove all virtualenv artifacts
	rm -rf .venv

style: ## check style with ruff and black
	$(RUFF) check --fix .

test: ## run tests quickly with the default Python
	$(PYTEST) --maxfail=1 --disable-warnings

dist: ## builds source and wheel package
	@$(MAKE) clean
	python -m build

## install uv if not available
install_uv:
	@command -v uv >/dev/null 2>&1 || { echo "Installing uv..."; curl -LsSf https://astral.sh/uv/install.sh | sh; }
	@echo "uv is installed"

dev: ## set up python environment with uv (preferred method)
	@$(MAKE) clean install_uv
	@echo "Setting up development environment with uv..."
	$(UV) venv .venv
	bash -c "source .venv/bin/activate && \
		uv pip install -e '.[dev]' && \
		pre-commit install"
	@echo "Development environment setup complete!"

prod: ## set up python environment for production with uv
	@$(MAKE) clean install_uv
	@echo "Setting up production environment with uv..."
	$(UV) venv .venv
	$(UV) pip install .
	bash -c "source .venv/bin/activate && \
		uv pip install -e ."
	@echo "Production environment setup complete!"

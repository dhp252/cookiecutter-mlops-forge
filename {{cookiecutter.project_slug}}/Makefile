.PHONY: clean-all clean clean-build clean-pyc clean-test clean-env coverage dist docs help install lint lint/flake8 lint/ruff format serve test test-all validate_data install_with_uv install_uv setup_dev_env

.DEFAULT_GOAL := help

VENV_BIN := .venv/bin
MYPY := $(VENV_BIN)/mypy
PYTEST := $(VENV_BIN)/pytest
COVERAGE := $(VENV_BIN)/coverage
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

help:
	@python -c "$$PRINT_HELP_PYSCRIPT" < $(MAKEFILE_LIST)

## remove all build, test, coverage and Python artifacts
clean-all: clean clean-env

## remove all build, test, coverage and Python artifacts
clean: clean-build clean-pyc clean-test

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

## remove test and coverage artifacts
clean-env:
	rm -rf .venv

lint: lint/flake8 lint/ruff ## check style

## check style with flake8
lint/flake8:
	flake8 src tests

## check style with ruff
lint/ruff:
	$(RUFF) check .

## run tests quickly with the default Python
test:
	$(PYTEST) --maxfail=1 --disable-warnings

## run tests on every Python version with tox
test-all:
	tox

## check code coverage quickly with the default Python
coverage:
	$(COVERAGE) run --source src -m pytest
	$(COVERAGE) report -m
	$(COVERAGE) html
	$(BROWSER) htmlcov/index.html

## generate Sphinx HTML documentation, including API docs
docs:
	rm -f docs/dstk.rst
	rm -f docs/modules.rst
	sphinx-apidoc -o docs/ src
	$(MAKE) -C docs clean
	$(MAKE) -C docs html
	$(BROWSER) docs/_build/html/index.html

## compile the docs watching for changes
servedocs: docs
	watchmedo shell-command -p '*.rst' -c '$(MAKE) -C docs html' -R -D .

## builds source and wheel package
dist: clean
	python -m build

## install uv if not available
install_uv:
	@command -v uv >/dev/null 2>&1 || { echo "Installing uv..."; curl -LsSf https://astral.sh/uv/install.sh | sh; }
	@echo "uv is installed"

## setup python environment with uv (preferred method)
setup_dev_env: clean install_uv
	@echo "Setting up development environment with uv..."
	$(UV) venv .venv
	$(UV) pip install -e ".[dev]"
	$(UV) pip install pre-commit
	$(VENV_BIN)/pre-commit install
	@echo "Development environment setup complete!"

## install the package to the active Python's site-packages (legacy)
install_with_pip: clean
	@echo "Installing with pip (legacy method)..."
	python -m venv .venv
	$(PIP) install --upgrade pip
	$(PIP) install -e ".[dev]"
	$(PRE_COMMIT) install

## install the package with uv (preferred method)
install_with_uv: setup_dev_env

## format code using Ruff
format:
	$(RUFF) --fix .

## serve generated docs locally
serve:
	docs
	python -m http.server --directory docs/_build/html

## Validate data with selected tool
validate_data:
	python -m src.{{cookiecutter.project_slug}}.data.validate_data --tool=auto

# {{ cookiecutter.project_name }}

{{ cookiecutter.project_description }}

## Installation

This project uses `uv` as the recommended Python package installer and environment manager.

### Quick Setup

```bash
# Setup development environment with uv (recommended)
make setup_dev_env

# Alternatively, use pip (legacy)
make install_with_pip
```

### Manual Setup

```bash
# Install uv if you don't have it
curl -LsSf https://astral.sh/uv/install.sh | sh

# Create and activate virtual environment
uv venv .venv
source .venv/bin/activate

# Install the project in development mode
uv pip install -e ".[dev]"

# Install pre-commit hooks
pre-commit install
```

## Development

This project uses pre-commit hooks to enforce code quality.

## License

{{ cookiecutter.open_source_license }}

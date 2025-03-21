# Cookiecutter MLOps Project Template

A comprehensive cookiecutter template for data science and machine learning projects with MLOps best practices built-in.

## Features

- **Modular Project Structure** - Organized layout for code, data, models, and documentation
- **Modern Python Tooling**:
  - Fast dependency management with uv
  - Type checking with mypy
  - Code formatting and linting with Ruff
  - Pre-commit hooks for code quality

- **MLOps Components**:
  - **Experiment Tracking**: Optional MLflow integration for tracking experiments, metrics, and artifacts
  - **Data Version Control**: Optional DVC integration for versioning data and models
  - **Model Serving**: Optional FastAPI-based prediction service with batch processing
  - **UI Frameworks**: Choose between Streamlit or Gradio for dashboards and model demos
  - **Data Quality**: Choose between Great Expectations or Pandera for data validation
  - **Containerization**: Docker and docker-compose for reproducible deployments
  - **CI/CD**: GitHub Actions workflows for testing and deployment

- **Configuration Management**:
  - Hydra for hierarchical configuration
  - Environment-specific settings
  - Type-safe configurations

- **Development Environment**:
  - Makefile for common development tasks
  - Pre-configured pytest setup with coverage
  - Jupyter notebook templates for exploration, training, and evaluation

## Installation

Make sure you have cookiecutter installed:

```bash
pip install cookiecutter
```

Then generate a new MLOps project:

```bash
cookiecutter https://github.com/yourusername/cookiecutter-mlops-template
```

## Project Structure

```
├── data/             # Data directory (git ignored by default)
├── docs/             # Documentation
├── logs/             # Logs directory (git ignored by default)
├── notebooks/        # Jupyter notebooks
├── src/              # Source code
│   └── {{ cookiecutter.project_slug }}/   # Main package
├── tests/            # Test files
├── .env_template     # Template for environment variables
├── .gitignore        # Git ignore file
├── Makefile          # Makefile for common tasks
├── pyproject.toml    # Project configuration
└── README.md         # Project README
```

## License

This template is licensed under the MIT License.

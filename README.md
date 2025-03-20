# Cookiecutter Template for {{ cookiecutter.project_name }}

A cookiecutter template for data science and machine learning projects.

## Features

- Project structure for data science/ML projects
- Pre-configured development environment with pytest, pre-commit hooks, etc.
- Jupyter notebooks for data analysis, modeling and deployment
- Optional Azure integration
- Configuration management

## Usage

```bash
pip install cookiecutter
cookiecutter https://github.com/yourusername/cookiecutter-data-science-template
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

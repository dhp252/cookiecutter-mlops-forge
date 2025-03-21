# {{ cookiecutter.project_name }} - Architecture Documentation

This document provides an overview of the architecture and components of the {{ cookiecutter.project_name }} project.

## Project Overview

{{ cookiecutter.project_description }}

This project follows MLOps best practices and is designed to support the full ML lifecycle, from data preparation through model training, evaluation, and deployment.

## Core Components

### 1. Data Processing Pipeline

- **Location**: `src/{{ cookiecutter.project_slug }}/data/`
- **Purpose**: Handles data ingestion, cleaning, and feature engineering
- **Key Files**:
  - Data validation using {% if cookiecutter.data_quality_tool == "great_expectations" %}Great Expectations{% elif cookiecutter.data_quality_tool == "pandera" %}Pandera{% else %}configurable validation tools{% endif %}
  - Feature engineering and preprocessing utilities

### 2. Model Training

- **Location**: `src/{{ cookiecutter.project_slug }}/models/`
- **Purpose**: Model definition, training, and evaluation
- **Key Files**:
  - `train.py`: Defines training pipeline with MLflow tracking
  - Configuration defined in `conf/` directory using Hydra

### 3. Model Serving

{% if cookiecutter.include_fastapi == "yes" %}
- **Location**: `src/{{ cookiecutter.project_slug }}/serve/`
- **Purpose**: Expose trained models through a FastAPI service
- **Key Files**:
  - `app.py`: FastAPI application with prediction endpoints
  - Supports single predictions and batch processing
{% else %}
- Not included in this project configuration
{% endif %}

### 4. UI/Dashboard

{% if cookiecutter.ui_framework == "streamlit" %}
- **Location**: `src/{{ cookiecutter.project_slug }}/dashboard/`
- **Purpose**: Streamlit-based dashboard for model monitoring and data exploration
- **Key Files**:
  - `app.py`: Streamlit dashboard with model metrics and data visualization
{% elif cookiecutter.ui_framework == "gradio" %}
- **Location**: `src/{{ cookiecutter.project_slug }}/dashboard/`
- **Purpose**: Gradio-based dashboard for model monitoring and data exploration
- **Key Files**:
  - `app.py`: Gradio interface with model metrics and data visualization
{% else %}
- Not included in this project configuration
{% endif %}

### 5. Experiment Tracking

{% if cookiecutter.include_mlflow == "yes" %}
- **Technology**: MLflow
- **Purpose**: Track experiments, parameters, metrics, and model artifacts
- **Key Features**:
  - Experiment organization and comparison
  - Model versioning and registration
  - Integration with model training pipeline
{% else %}
- Not included in this project configuration
{% endif %}

### 6. Data Version Control

{% if cookiecutter.include_dvc == "yes" %}
- **Technology**: DVC (Data Version Control)
- **Purpose**: Version large data files and datasets
- **Key Features**:
  - Track changes to data over time
  - Remote storage configuration
  - Reproducible data pipeline
{% else %}
- Not included in this project configuration
{% endif %}

## Configuration Management

- **Technology**: Hydra
- **Location**: `conf/`
- **Purpose**: Configure application settings in a hierarchical and modular way
- **Key Features**:
  - Environment-specific configurations
  - Model hyperparameters
  - Path configurations

## Development & Deployment

### Development Tools

- **Code Quality**: pre-commit hooks, ruff, mypy
- **Package Management**: uv for fast dependency management
- **Testing**: pytest with coverage reporting

{% if cookiecutter.include_docker == "yes" %}
### Containerization

- **Technology**: Docker
- **Key Files**:
  - `Dockerfile`: Container definition for model serving
  - `docker-compose.yml`: Multi-container application setup
{% endif %}

{% if cookiecutter.include_github_actions == "yes" %}
### CI/CD

- **Technology**: GitHub Actions
- **Key Files**:
  - `.github/workflows/ci.yml`: Testing and validation
  - `.github/workflows/cd.yml`: Deployment pipeline
{% endif %}

## Data Flow Architecture

The typical data and process flow in this application:

1. Data ingestion and validation
2. Feature engineering and preprocessing
3. Model training with experiment tracking
4. Model evaluation and selection
5. Model deployment and serving
6. Monitoring via dashboards

## Technologies Used

- **Programming Language**: Python {{ cookiecutter.python_version }}
- **Data Processing**: pandas, numpy
- **Machine Learning**: scikit-learn, (extend with additional libraries as needed)
- **Model Tracking**: {% if cookiecutter.include_mlflow == "yes" %}MLflow{% else %}Not specified{% endif %}
- **Data Validation**: {% if cookiecutter.data_quality_tool == "great_expectations" %}Great Expectations{% elif cookiecutter.data_quality_tool == "pandera" %}Pandera{% else %}Not specified{% endif %}
- **API Framework**: {% if cookiecutter.include_fastapi == "yes" %}FastAPI{% else %}Not specified{% endif %}
- **UI Framework**: {% if cookiecutter.ui_framework == "streamlit" %}Streamlit{% elif cookiecutter.ui_framework == "gradio" %}Gradio{% else %}Not specified{% endif %}
- **Configuration**: Hydra
- **Data Version Control**: {% if cookiecutter.include_dvc == "yes" %}DVC{% else %}Not specified{% endif %}

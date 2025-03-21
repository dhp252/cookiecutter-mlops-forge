#!/usr/bin/env python
import os
import subprocess
import shutil

PROJECT_DIRECTORY = os.path.realpath(os.path.curdir)


def remove_file(filepath):
    os.remove(os.path.join(PROJECT_DIRECTORY, filepath))


def remove_dir(dirpath):
    shutil.rmtree(os.path.join(PROJECT_DIRECTORY, dirpath))


if __name__ == "__main__":
    print("Project successfully created!")

    # Process conditional files based on cookiecutter options
    if "{{ cookiecutter.include_mlflow }}" != "yes":
        # Remove MLflow related files
        if os.path.exists(os.path.join(PROJECT_DIRECTORY, "conf/experiment")):
            remove_dir(os.path.join(PROJECT_DIRECTORY, "conf/experiment"))

    if "{{ cookiecutter.include_dvc }}" != "yes":
        # Remove DVC related files
        if os.path.exists(os.path.join(PROJECT_DIRECTORY, ".dvc")):
            remove_dir(os.path.join(PROJECT_DIRECTORY, ".dvc"))

    if "{{ cookiecutter.include_fastapi }}" != "yes":
        # Remove FastAPI related files
        if os.path.exists(os.path.join(PROJECT_DIRECTORY, "src/{{ cookiecutter.project_slug }}/serve")):
            remove_dir(os.path.join(PROJECT_DIRECTORY, "src/{{ cookiecutter.project_slug }}/serve"))

    # Handle UI framework options
    if "{{ cookiecutter.ui_framework }}" == "none":
        # Remove all UI files
        if os.path.exists(os.path.join(PROJECT_DIRECTORY, "src/{{ cookiecutter.project_slug }}/dashboard")):
            remove_dir(os.path.join(PROJECT_DIRECTORY, "src/{{ cookiecutter.project_slug }}/dashboard"))
        if os.path.exists(os.path.join(PROJECT_DIRECTORY, "dashboard")):
            remove_dir(os.path.join(PROJECT_DIRECTORY, "dashboard"))
    elif "{{ cookiecutter.ui_framework }}" == "streamlit":
        # Remove Gradio files
        if os.path.exists(os.path.join(PROJECT_DIRECTORY, "src/{{ cookiecutter.project_slug }}/dashboard/gradio_app.py")):
            remove_file(os.path.join(PROJECT_DIRECTORY, "src/{{ cookiecutter.project_slug }}/dashboard/gradio_app.py"))
    elif "{{ cookiecutter.ui_framework }}" == "gradio":
        # Remove Streamlit files
        if os.path.exists(os.path.join(PROJECT_DIRECTORY, "src/{{ cookiecutter.project_slug }}/dashboard/app.py")):
            remove_file(os.path.join(PROJECT_DIRECTORY, "src/{{ cookiecutter.project_slug }}/dashboard/app.py"))
        # Rename gradio_app.py to app.py
        if os.path.exists(os.path.join(PROJECT_DIRECTORY, "src/{{ cookiecutter.project_slug }}/dashboard/gradio_app.py")):
            os.rename(
                os.path.join(PROJECT_DIRECTORY, "src/{{ cookiecutter.project_slug }}/dashboard/gradio_app.py"),
                os.path.join(PROJECT_DIRECTORY, "src/{{ cookiecutter.project_slug }}/dashboard/app.py")
            )

    # Handle data quality tool options
    if "{{ cookiecutter.data_quality_tool }}" == "none":
        # Remove all data quality files
        validate_files = [
            "src/{{ cookiecutter.project_slug }}/data/validate.py",
            "src/{{ cookiecutter.project_slug }}/data/validate_pandera.py",
            "src/{{ cookiecutter.project_slug }}/data/validate_data.py"
        ]
        for file in validate_files:
            file_path = os.path.join(PROJECT_DIRECTORY, file)
            if os.path.exists(file_path):
                remove_file(file_path)
    elif "{{ cookiecutter.data_quality_tool }}" == "great_expectations":
        # Remove Pandera files
        pandera_path = os.path.join(PROJECT_DIRECTORY, "src/{{ cookiecutter.project_slug }}/data/validate_pandera.py")
        if os.path.exists(pandera_path):
            remove_file(pandera_path)
    elif "{{ cookiecutter.data_quality_tool }}" == "pandera":
        # Remove Great Expectations files
        ge_path = os.path.join(PROJECT_DIRECTORY, "src/{{ cookiecutter.project_slug }}/data/validate.py")
        if os.path.exists(ge_path):
            remove_file(ge_path)
        # Rename validate_pandera.py to validate.py
        if os.path.exists(os.path.join(PROJECT_DIRECTORY, "src/{{ cookiecutter.project_slug }}/data/validate_pandera.py")):
            os.rename(
                os.path.join(PROJECT_DIRECTORY, "src/{{ cookiecutter.project_slug }}/data/validate_pandera.py"),
                os.path.join(PROJECT_DIRECTORY, "src/{{ cookiecutter.project_slug }}/data/validate.py")
            )

    if "{{ cookiecutter.include_docker }}" != "yes":
        # Remove Docker related files
        if os.path.exists(os.path.join(PROJECT_DIRECTORY, "Dockerfile")):
            remove_file(os.path.join(PROJECT_DIRECTORY, "Dockerfile"))
        if os.path.exists(os.path.join(PROJECT_DIRECTORY, "docker-compose.yml")):
            remove_file(os.path.join(PROJECT_DIRECTORY, "docker-compose.yml"))
        if os.path.exists(os.path.join(PROJECT_DIRECTORY, "dashboard/Dockerfile.dashboard")):
            remove_file(os.path.join(PROJECT_DIRECTORY, "dashboard/Dockerfile.dashboard"))

    if "{{ cookiecutter.include_github_actions }}" != "yes":
        # Remove GitHub Actions related files
        if os.path.exists(os.path.join(PROJECT_DIRECTORY, ".github")):
            remove_dir(os.path.join(PROJECT_DIRECTORY, ".github"))

    # Initialize git repository
    try:
        subprocess.check_call(["git", "init"], cwd=PROJECT_DIRECTORY)
        print("Git repository initialized.")
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("Could not initialize git repository. Please run 'git init' manually.")

    print(
        "\nNext steps:\n"
        "1. Install uv if you don't have it: curl -LsSf https://astral.sh/uv/install.sh | sh\n"
        "2. Setup development environment: make setup_dev_env\n"
        "3. Activate the virtual environment: source .venv/bin/activate\n"
        "4. Start developing!"
    )

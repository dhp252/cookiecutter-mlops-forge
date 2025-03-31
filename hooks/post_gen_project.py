#!/usr/bin/env python
import os
import shutil
import subprocess
import platform
import re

PROJECT_DIRECTORY = os.path.realpath(os.path.curdir)


def remove_file(filepath):
    """Remove a file if it exists."""
    full_path = os.path.join(PROJECT_DIRECTORY, filepath)
    if os.path.exists(full_path):
        os.remove(full_path)


def remove_dir(dirpath):
    """Remove a directory if it exists."""
    full_path = os.path.join(PROJECT_DIRECTORY, dirpath)
    if os.path.exists(full_path):
        shutil.rmtree(full_path)


def replace_in_file(file_path, pattern, replacement):
    """Replace a pattern in a file with a replacement string."""
    with open(file_path, 'r') as file:
        file_content = file.read()

    file_content = re.sub(pattern, replacement, file_content)

    with open(file_path, 'w') as file:
        file.write(file_content)


def update_roo_system_prompts():
    """Update the Roo system prompt files with runtime values."""
    roo_dir = os.path.join(PROJECT_DIRECTORY, ".roo")
    if not os.path.exists(roo_dir):
        print("No .roo directory found. Skipping system prompt updates.")
        return

    # Detect OS
    system = platform.system()
    if system == "Darwin":  # macOS
        os_name = f"macOS {platform.mac_ver()[0]}"
    elif system == "Windows":  # Windows
        os_name = f"Windows {platform.release()}"
    else:  # Linux or other
        os_name = f"{system} {platform.release()}"

    # Set shell, home and workspace
    if system == "Windows":
        shell = "powershell"
    else:
        shell = "bash"  # Default for Unix-based systems

    home_dir = os.path.expanduser("~")
    workspace_dir = PROJECT_DIRECTORY

    # Construct other paths based on the platform
    if system == "Windows":
        # Windows-specific paths
        vscode_user_dir = os.path.join(home_dir, "AppData", "Roaming", "Code", "User")
        global_settings = os.path.join(vscode_user_dir, "globalStorage", "rooveterinaryinc.roo-cline", "settings", "cline_custom_modes.json")
        mcp_location = os.path.join(home_dir, "AppData", "Local", "Roo-Code", "MCP")
        mcp_settings = os.path.join(vscode_user_dir, "globalStorage", "rooveterinaryinc.roo-cline", "settings", "cline_mcp_settings.json")
    else:
        # Unix-based paths (macOS and Linux)
        global_settings = os.path.join(home_dir, ".vscode-server/data/User/globalStorage/rooveterinaryinc.roo-cline/settings/cline_custom_modes.json")
        mcp_location = os.path.join(home_dir, ".local/share/Roo-Code/MCP")
        mcp_settings = os.path.join(home_dir, ".vscode-server/data/User/globalStorage/rooveterinaryinc.roo-cline/settings/cline_mcp_settings.json")

    # Find all system prompt files
    for root, _, files in os.walk(roo_dir):
        for file in files:
            if file.startswith("system-prompt-"):
                file_path = os.path.join(root, file)
                print(f"Updating: {file_path}")

                # Basic replacements
                replace_in_file(file_path, r'os: "OS_PLACEHOLDER"', f'os: "{os_name}"')
                replace_in_file(file_path, r'shell: "SHELL_PLACEHOLDER"', f'shell: "{shell}"')
                replace_in_file(file_path, r'home_directory: "HOME_PLACEHOLDER"', f'home_directory: "{home_dir}"')
                replace_in_file(file_path, r'working_directory: "WORKSPACE_PLACEHOLDER"', f'working_directory: "{workspace_dir}"')

                # Complex path replacements
                replace_in_file(file_path, r'location: "MCP_LOCATION_PLACEHOLDER"', f'location: "{mcp_location}"')
                replace_in_file(file_path, r'config_path: "MCP_SETTINGS_PLACEHOLDER"', f'config_path: "{mcp_settings}"')
                replace_in_file(file_path, r'GLOBAL_SETTINGS_PLACEHOLDER', global_settings)

                print(f"Completed: {file_path}")


if __name__ == "__main__":
    print("Project successfully created!")

    # Process conditional files based on cookiecutter options
    if "{{ cookiecutter.include_mlflow }}" != "yes":
        # Remove MLflow related files
        if "{{ cookiecutter.include_hydra }}" == "yes" and os.path.exists(
            os.path.join(PROJECT_DIRECTORY, "conf/experiment")
        ):
            remove_dir("conf/experiment")

    if "{{ cookiecutter.include_dvc }}" != "yes":
        # Remove DVC related files
        if os.path.exists(os.path.join(PROJECT_DIRECTORY, ".dvc")):
            remove_dir(".dvc")

    if "{{ cookiecutter.include_fastapi }}" != "yes":
        # Remove FastAPI related files
        if os.path.exists(
            os.path.join(PROJECT_DIRECTORY, "src/{{ cookiecutter.project_slug }}/serve")
        ):
            remove_dir("src/{{ cookiecutter.project_slug }}/serve")

    # Handle UI framework options
    if "{{ cookiecutter.ui_framework }}" == "none":
        # Remove all UI files
        if os.path.exists(
            os.path.join(
                PROJECT_DIRECTORY, "src/{{ cookiecutter.project_slug }}/dashboard"
            )
        ):
            remove_dir("src/{{ cookiecutter.project_slug }}/dashboard")
        if os.path.exists(os.path.join(PROJECT_DIRECTORY, "dashboard")):
            remove_dir("dashboard")
    elif "{{ cookiecutter.ui_framework }}" == "streamlit":
        # Remove Gradio files
        if os.path.exists(
            os.path.join(
                PROJECT_DIRECTORY,
                "src/{{ cookiecutter.project_slug }}/dashboard/gradio_app.py",
            )
        ):
            remove_file("src/{{ cookiecutter.project_slug }}/dashboard/gradio_app.py")
    elif "{{ cookiecutter.ui_framework }}" == "gradio":
        # Remove Streamlit files
        if os.path.exists(
            os.path.join(
                PROJECT_DIRECTORY,
                "src/{{ cookiecutter.project_slug }}/dashboard/app.py",
            )
        ):
            remove_file("src/{{ cookiecutter.project_slug }}/dashboard/app.py")
        # Rename gradio_app.py to app.py
        if os.path.exists(
            os.path.join(
                PROJECT_DIRECTORY,
                "src/{{ cookiecutter.project_slug }}/dashboard/gradio_app.py",
            )
        ):
            os.rename(
                os.path.join(
                    PROJECT_DIRECTORY,
                    "src/{{ cookiecutter.project_slug }}/dashboard/gradio_app.py",
                ),
                os.path.join(
                    PROJECT_DIRECTORY,
                    "src/{{ cookiecutter.project_slug }}/dashboard/app.py",
                ),
            )

    # Handle data quality tool options
    if "{{ cookiecutter.data_quality_tool }}" == "none":
        # Remove all data quality files
        validate_files = [
            "src/{{ cookiecutter.project_slug }}/data/validate.py",
            "src/{{ cookiecutter.project_slug }}/data/validate_pandera.py",
            "src/{{ cookiecutter.project_slug }}/data/validate_data.py",
        ]
        for file in validate_files:
            file_path = os.path.join(PROJECT_DIRECTORY, file)
            if os.path.exists(file_path):
                remove_file(file)
        # Remove the data directory if it is empty
        data_dir = os.path.join(
            PROJECT_DIRECTORY, "src/{{ cookiecutter.project_slug }}/data"
        )
        if os.path.exists(data_dir) and not os.listdir(data_dir):
            remove_dir(data_dir)
    elif "{{ cookiecutter.data_quality_tool }}" == "great_expectations":
        # Remove Pandera files
        if os.path.exists(
            os.path.join(
                PROJECT_DIRECTORY,
                "src/{{ cookiecutter.project_slug }}/data/validate_pandera.py",
            )
        ):
            remove_file("src/{{ cookiecutter.project_slug }}/data/validate_pandera.py")
    elif "{{ cookiecutter.data_quality_tool }}" == "pandera":
        # Remove Great Expectations files
        if os.path.exists(
            os.path.join(
                PROJECT_DIRECTORY,
                "src/{{ cookiecutter.project_slug }}/data/validate.py",
            )
        ):
            remove_file("src/{{ cookiecutter.project_slug }}/data/validate.py")
        # Rename validate_pandera.py to validate.py
        if os.path.exists(
            os.path.join(
                PROJECT_DIRECTORY,
                "src/{{ cookiecutter.project_slug }}/data/validate_pandera.py",
            )
        ):
            os.rename(
                os.path.join(
                    PROJECT_DIRECTORY,
                    "src/{{ cookiecutter.project_slug }}/data/validate_pandera.py",
                ),
                os.path.join(
                    PROJECT_DIRECTORY,
                    "src/{{ cookiecutter.project_slug }}/dashboard/validate.py",
                )
                if os.path.exists(
                    os.path.join(
                        PROJECT_DIRECTORY,
                        "src/{{ cookiecutter.project_slug }}/dashboard",
                    )
                )
                else os.path.join(
                    PROJECT_DIRECTORY,
                    "src/{{ cookiecutter.project_slug }}/data/validate.py",
                ),
            )

    if "{{ cookiecutter.include_docker }}" != "yes":
        # Remove Docker related files
        docker_files = [
            "Dockerfile",
            "docker-compose.yml",
            "dashboard/Dockerfile.dashboard",
        ]
        for file in docker_files:
            if os.path.exists(os.path.join(PROJECT_DIRECTORY, file)):
                remove_file(file)

    # Handle GitHub Actions
    if "{{ cookiecutter.include_github_actions }}" != "yes":
        # Remove GitHub Actions directory and files
        if os.path.exists(os.path.join(PROJECT_DIRECTORY, ".github")):
            remove_dir(".github")
        # Ensure these files don't get created in the first place
        workflow_files = [".github/workflows/ci.yml", ".github/workflows/cd.yml"]
        for file in workflow_files:
            if os.path.exists(os.path.join(PROJECT_DIRECTORY, file)):
                remove_file(file)

    if "{{ cookiecutter.include_hydra }}" != "yes":
        # Remove Hydra-related files and directories
        if os.path.exists(os.path.join(PROJECT_DIRECTORY, "conf")):
            remove_dir("conf")

        # Remove or modify files that depend on Hydra
        hydra_dependent_files = [
            "src/{{ cookiecutter.project_slug }}/models/train.py",
            "src/{{ cookiecutter.project_slug }}/data/validate.py",
            "src/{{ cookiecutter.project_slug }}/data/validate_pandera.py",
            "src/{{ cookiecutter.project_slug }}/data/validate_data.py",
        ]

        for file in hydra_dependent_files:
            file_path = os.path.join(PROJECT_DIRECTORY, file)
            if os.path.exists(file_path):
                # For now, we're just removing these files when Hydra is disabled
                # A more complete solution would be to provide alternative versions without Hydra
                remove_file(file)

    # Handle RooCode CinosFlow option
    if "{{ cookiecutter.use_roocode }}" != "yes":
        # Remove .roo directory if not using RooCode CinosFlow
        if os.path.exists(os.path.join(PROJECT_DIRECTORY, ".roo")):
            remove_dir(".roo")

        # Remove other RooCode related files
        roocode_files = []

        # Find and remove all .clinerules* files
        for file in os.listdir(PROJECT_DIRECTORY):
            if file.startswith(".clinerules"):
                roocode_files.append(file)

        # Add other specific files
        roocode_files.extend([".rooignore", ".roomodes"])

        # Remove all identified files
        for file in roocode_files:
            if os.path.exists(os.path.join(PROJECT_DIRECTORY, file)):
                remove_file(file)
    else:
        # Update the Roo system prompt files with runtime values if using CinosFlow
        update_roo_system_prompts()

    # Remove insert-variables.sh as it's no longer needed
    if os.path.exists(os.path.join(PROJECT_DIRECTORY, "insert-variables.sh")):
        remove_file("insert-variables.sh")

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

#!/usr/bin/env python
import os
import subprocess

PROJECT_DIRECTORY = os.path.realpath(os.path.curdir)


def remove_file(filepath):
    os.remove(os.path.join(PROJECT_DIRECTORY, filepath))


if __name__ == "__main__":
    print("Project successfully created!")

    # Initialize git repository
    try:
        subprocess.check_call(["git", "init"], cwd=PROJECT_DIRECTORY)
        print("Git repository initialized.")
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("Could not initialize git repository. Please run 'git init' manually.")

    print(
        "\nNext steps:\n"
        "1. Create a virtual environment: python -m venv .venv\n"
        "2. Activate the virtual environment\n"
        "3. Install dependencies: make install_with_pip or make install_with_uv\n"
        "4. Start developing!"
    )

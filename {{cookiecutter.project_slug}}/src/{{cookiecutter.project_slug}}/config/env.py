"""Environment configuration for {{ cookiecutter.project_name }}."""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
env_path = Path(__file__).parents[3] / ".env"
load_dotenv(dotenv_path=env_path)

# Add your environment variables here

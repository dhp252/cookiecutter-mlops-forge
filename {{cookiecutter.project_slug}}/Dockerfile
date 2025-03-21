FROM python:3.12-slim

WORKDIR /app

# Install uv
RUN pip install uv

# Copy project files
COPY pyproject.toml README.md ./
COPY src ./src

# Install the package and dependencies using uv
RUN uv pip install .

# Copy the rest of the application
COPY . .

# Set environment variables
ENV PYTHONPATH=/app
ENV MODEL_PATH=/app/models/model
ENV PORT=8000

# Expose the port the app runs on
EXPOSE ${PORT}

# Command to run the API
CMD ["uvicorn", "src.{{cookiecutter.project_slug}}.serve.app:app", "--host", "0.0.0.0", "--port", "${PORT}"]

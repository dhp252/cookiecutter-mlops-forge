FROM python:3.12-slim

WORKDIR /app

# Copy only requirements to cache them in docker layer
COPY requirements.txt .

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy project
COPY . .

# Set environment variables
ENV PYTHONPATH=/app
ENV MODEL_PATH=/app/models/model
ENV PORT=8000

# Expose the port the app runs on
EXPOSE ${PORT}

# Command to run the API
CMD ["uvicorn", "src.{{cookiecutter.project_slug}}.serve.app:app", "--host", "0.0.0.0", "--port", "${PORT}"]

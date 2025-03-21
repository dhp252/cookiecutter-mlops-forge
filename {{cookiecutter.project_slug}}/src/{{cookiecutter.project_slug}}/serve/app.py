"""FastAPI app for serving {{ cookiecutter.project_name }} model predictions."""

import logging
import os
from typing import Dict, List, Union, Any

import mlflow
import pandas as pd
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="{{ cookiecutter.project_name }} API",
    description="API for {{ cookiecutter.project_name }} predictions",
    version="{{ cookiecutter.version }}",
)

# Load the model
model = None


class PredictionInput(BaseModel):
    """Input data for prediction."""

    # Customize with your model's input features
    features: Dict[str, Union[float, int, str]] = Field(
        ..., description="Input features for prediction"
    )


class PredictionResult(BaseModel):
    """Results from a prediction."""

    prediction: float = Field(..., description="The predicted value")
    model_version: str = Field(..., description="Version of the model used")


class BatchPredictionInput(BaseModel):
    """Batch input data for prediction."""

    instances: List[Dict[str, Union[float, int, str]]] = Field(
        ..., description="List of input instances for batch prediction"
    )


class BatchPredictionResult(BaseModel):
    """Results from a batch prediction."""

    predictions: List[float] = Field(..., description="The predicted values")
    model_version: str = Field(..., description="Version of the model used")


@app.on_event("startup")
def load_model():
    """Load the ML model on startup."""
    global model
    try:
        # Load from local path or MLflow
        model_path = os.getenv("MODEL_PATH", "models/model")
        if os.getenv("MLFLOW_TRACKING_URI"):
            # If MLflow is configured, load from there
            run_id = os.getenv("MLFLOW_RUN_ID")
            if run_id:
                model = mlflow.pyfunc.load_model(f"runs:/{run_id}/model")
            else:
                model_name = os.getenv("MLFLOW_MODEL_NAME", "{{ cookiecutter.project_slug }}_model")
                model_stage = os.getenv("MLFLOW_MODEL_STAGE", "Production")
                model = mlflow.pyfunc.load_model(f"models:/{model_name}/{model_stage}")
        else:
            # Load from local path
            model = mlflow.pyfunc.load_model(model_path)
        logger.info(f"Model loaded successfully from {model_path}")
    except Exception as e:
        logger.error(f"Error loading model: {e}")
        raise


@app.get("/")
def read_root():
    """Root endpoint."""
    return {"message": "Welcome to the {{ cookiecutter.project_name }} API"}


@app.get("/health")
def health_check():
    """Health check endpoint."""
    if model is None:
        raise HTTPException(status_code=503, detail="Model not loaded")
    return {"status": "healthy"}


@app.post("/predict", response_model=PredictionResult)
def predict(input_data: PredictionInput):
    """Make single prediction."""
    if model is None:
        raise HTTPException(status_code=503, detail="Model not loaded")

    try:
        # Convert input to DataFrame
        df = pd.DataFrame([input_data.features])
        prediction = model.predict(df)[0]
        return PredictionResult(
            prediction=float(prediction),
            model_version=os.getenv("MODEL_VERSION", "unknown"),
        )
    except Exception as e:
        logger.error(f"Prediction error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/batch-predict", response_model=BatchPredictionResult)
def batch_predict(input_data: BatchPredictionInput):
    """Make batch predictions."""
    if model is None:
        raise HTTPException(status_code=503, detail="Model not loaded")

    try:
        # Convert input to DataFrame
        df = pd.DataFrame(input_data.instances)
        predictions = model.predict(df).tolist()
        return BatchPredictionResult(
            predictions=predictions,
            model_version=os.getenv("MODEL_VERSION", "unknown"),
        )
    except Exception as e:
        logger.error(f"Batch prediction error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

"""Model training module for {{ cookiecutter.project_name }}."""

import os
import logging
import mlflow
import hydra
from omegaconf import DictConfig
import pandas as pd
from sklearn.model_selection import train_test_split
from typing import Tuple, Dict, Any

logger = logging.getLogger(__name__)


def load_data(data_path: str) -> pd.DataFrame:
    """Load training data.

    Args:
        data_path: Path to the training data file

    Returns:
        DataFrame with training data
    """
    logger.info(f"Loading data from {data_path}")
    return pd.read_csv(data_path)


def preprocess_data(
    df: pd.DataFrame, target_column: str, test_size: float = 0.2, random_state: int = 42
) -> Tuple[pd.DataFrame, pd.DataFrame, pd.Series, pd.Series]:
    """Prepare data for training and testing.

    Args:
        df: Input DataFrame
        target_column: Name of the target column
        test_size: Proportion of data to use for testing
        random_state: Random seed for reproducibility

    Returns:
        Tuple of (X_train, X_test, y_train, y_test)
    """
    logger.info("Preprocessing data")
    X = df.drop(columns=[target_column])
    y = df[target_column]
    return train_test_split(X, y, test_size=test_size, random_state=random_state)


def train_model(X_train, y_train, model_params: Dict[str, Any] = None):
    """Train a model with the given parameters.

    Args:
        X_train: Training features
        y_train: Training target values
        model_params: Model hyperparameters

    Returns:
        Trained model
    """
    logger.info("Training model")
    # Example with a simple model - replace with your actual model
    from sklearn.ensemble import RandomForestRegressor

    model_params = model_params or {"n_estimators": 100, "random_state": 42}
    model = RandomForestRegressor(**model_params)
    model.fit(X_train, y_train)
    return model


def evaluate_model(model, X_test, y_test):
    """Evaluate the model and return metrics.

    Args:
        model: Trained model
        X_test: Test features
        y_test: Test target values

    Returns:
        Dictionary of evaluation metrics
    """
    import numpy as np
    from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score

    logger.info("Evaluating model")
    y_pred = model.predict(X_test)
    mse = mean_squared_error(y_test, y_pred)
    rmse = np.sqrt(mse)
    mae = mean_absolute_error(y_test, y_pred)
    r2 = r2_score(y_test, y_pred)

    metrics = {"mse": mse, "rmse": rmse, "mae": mae, "r2": r2}
    logger.info(f"Model metrics: {metrics}")
    return metrics


@hydra.main(config_path="../../conf", config_name="config")
def main(cfg: DictConfig):
    """Main training function using Hydra for configuration.

    Args:
        cfg: Hydra configuration
    """
    mlflow.set_experiment(cfg.experiment.name)

    with mlflow.start_run():
        # Log parameters
        mlflow.log_params(cfg.model.params)

        # Load and preprocess data
        data = load_data(cfg.data.train_path)
        X_train, X_test, y_train, y_test = preprocess_data(
            data, cfg.data.target_column, cfg.data.test_size, cfg.random_seed
        )

        # Train model
        model = train_model(X_train, y_train, cfg.model.params)

        # Evaluate model
        metrics = evaluate_model(model, X_test, y_test)

        # Log metrics
        mlflow.log_metrics(metrics)

        # Log model
        mlflow.sklearn.log_model(model, "model")

        # Save model locally
        model_path = os.path.join(cfg.model.output_path, "model.pkl")
        os.makedirs(os.path.dirname(model_path), exist_ok=True)
        mlflow.sklearn.save_model(model, model_path)

        logger.info(f"Model saved to {model_path}")
        logger.info(f"Run ID: {mlflow.active_run().info.run_id}")


if __name__ == "__main__":
    main()

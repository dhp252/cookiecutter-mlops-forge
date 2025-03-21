"""Data validation module using Great Expectations."""

import os
import logging
import great_expectations as ge
import pandas as pd
import hydra
from omegaconf import DictConfig

logger = logging.getLogger(__name__)


def validate_dataset(df: pd.DataFrame, expectations_path: str) -> dict:
    """Validate the dataset against expectations.

    Args:
        df: DataFrame to validate
        expectations_path: Path to the expectations file

    Returns:
        Validation results
    """
    context = ge.data_context.DataContext()
    expectation_suite_name = "default"

    # Create a batch of data
    batch = context.get_batch(
        {
            "dataset": df,
            "datasource": "pandas",
            "data_asset_name": "data",
        },
        expectation_suite_name=expectation_suite_name,
    )

    # Run validation
    results = batch.validate()

    # Log results
    success = results["success"]
    if success:
        logger.info("Data validation passed!")
    else:
        logger.warning("Data validation failed!")
        for result in results["results"]:
            if not result["success"]:
                logger.warning(f"Failed expectation: {result['expectation_config']['expectation_type']}")

    return results


@hydra.main(config_path="../../conf", config_name="config")
def main(cfg: DictConfig):
    """Main function to validate a dataset.

    Args:
        cfg: Hydra configuration
    """
    # Load data
    data_path = cfg.data.train_path
    logger.info(f"Loading data from {data_path}")
    df = pd.read_csv(data_path)

    # Validate data
    expectations_path = os.path.join(
        cfg.output_dir, "expectations", "default.json"
    )
    results = validate_dataset(df, expectations_path)

    # Save validation results
    output_path = os.path.join(
        cfg.output_dir, "validations", "validation_results.json"
    )
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    import json
    with open(output_path, "w") as f:
        json.dump(results, f)

    logger.info(f"Validation results saved to {output_path}")


if __name__ == "__main__":
    main()

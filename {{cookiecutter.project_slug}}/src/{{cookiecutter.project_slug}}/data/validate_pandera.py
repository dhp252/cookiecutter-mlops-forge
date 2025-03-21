"""Data validation module using Pandera."""

import os
import logging
import pandas as pd
import pandera as pa
from pandera.typing import DataFrame
from typing import Any, Dict, Optional, Type
import hydra
from omegaconf import DictConfig
import json

logger = logging.getLogger(__name__)


class DataSchema:
    """Dynamic schema class for data validation."""

    @classmethod
    def create_schema(cls, data: pd.DataFrame, schema_config: Optional[Dict[str, Any]] = None) -> pa.DataFrameSchema:
        """Create a schema based on data and config.

        Args:
            data: Sample DataFrame to infer schema from
            schema_config: Config with specific validation rules

        Returns:
            A Pandera schema for validation
        """
        schema_config = schema_config or {}

        # Start with basic inferred schema
        schema = pa.infer_schema(data)

        # Apply custom validation rules from config if provided
        if schema_config:
            column_schemas = {}

            for col_name, col_schema in schema.columns.items():
                if col_name in schema_config:
                    col_rules = schema_config[col_name]

                    # Update column schema with custom rules
                    if "nullable" in col_rules:
                        col_schema.nullable = col_rules["nullable"]

                    if "checks" in col_rules:
                        for check_name, check_params in col_rules["checks"].items():
                            if check_name == "in_range":
                                col_schema.checks.append(
                                    pa.Check.in_range(
                                        min_value=check_params.get("min"),
                                        max_value=check_params.get("max")
                                    )
                                )
                            elif check_name == "isin":
                                col_schema.checks.append(
                                    pa.Check.isin(check_params.get("values", []))
                                )
                            elif check_name == "not_isin":
                                col_schema.checks.append(
                                    pa.Check.not_isin(check_params.get("values", []))
                                )
                            # Add other checks as needed

                column_schemas[col_name] = col_schema

            # Create new schema with updated column schemas
            schema = pa.DataFrameSchema(columns=column_schemas)

        return schema


def validate_dataset(df: pd.DataFrame, schema_path: Optional[str] = None) -> Dict[str, Any]:
    """Validate the dataset against a schema.

    Args:
        df: DataFrame to validate
        schema_path: Path to the schema config file (optional)

    Returns:
        Validation results
    """
    # Load schema config if provided
    schema_config = None
    if schema_path and os.path.exists(schema_path):
        with open(schema_path, "r") as f:
            schema_config = json.load(f)

    # Create or load schema
    try:
        schema = DataSchema.create_schema(df, schema_config)

        # Validate data
        logger.info("Validating data with Pandera")
        schema.validate(df, lazy=True)

        result = {
            "success": True,
            "message": "Data validation passed!",
            "failures": []
        }
        logger.info("Data validation passed!")

    except pa.errors.SchemaErrors as e:
        # Log validation errors
        logger.warning("Data validation failed!")
        failure_cases = e.failure_cases.to_dict(orient="records")

        result = {
            "success": False,
            "message": "Data validation failed!",
            "failures": failure_cases
        }

        for failure in failure_cases:
            logger.warning(f"Validation error: {failure}")

    return result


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

    # Get schema path from config
    schema_path = os.path.join(
        cfg.output_dir, "schemas", "pandera_schema.json"
    )

    # Validate data
    results = validate_dataset(df, schema_path)

    # Save validation results
    output_path = os.path.join(
        cfg.output_dir, "validations", "pandera_validation_results.json"
    )
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    with open(output_path, "w") as f:
        json.dump(results, f)

    logger.info(f"Validation results saved to {output_path}")

    if not results["success"]:
        logger.error(f"Validation failed with {len(results['failures'])} errors")
        return 1

    return 0


if __name__ == "__main__":
    main()

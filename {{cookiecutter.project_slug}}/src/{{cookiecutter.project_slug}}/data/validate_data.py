"""Helper module to validate data with the selected tool."""

import os
import argparse
import importlib.util
import logging
import pandas as pd
import hydra
from omegaconf import DictConfig

logger = logging.getLogger(__name__)

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)


def check_module_installed(module_name):
    """Check if a module is installed."""
    return importlib.util.find_spec(module_name) is not None


def validate_with_great_expectations(df, expectations_path):
    """Validate data using Great Expectations."""
    try:
        import great_expectations as ge
        from src.{{cookiecutter.project_slug}}.data.validate import validate_dataset

        return validate_dataset(df, expectations_path)
    except ImportError:
        logger.error("Great Expectations is not installed. Please install it first.")
        return {"success": False, "message": "Great Expectations not installed"}
    except Exception as e:
        logger.error(f"Error during Great Expectations validation: {e}")
        return {"success": False, "message": str(e)}


def validate_with_pandera(df, schema_path):
    """Validate data using Pandera."""
    try:
        import pandera as pa
        from src.{{cookiecutter.project_slug}}.data.validate_pandera import validate_dataset

        return validate_dataset(df, schema_path)
    except ImportError:
        logger.error("Pandera is not installed. Please install it first.")
        return {"success": False, "message": "Pandera not installed"}
    except Exception as e:
        logger.error(f"Error during Pandera validation: {e}")
        return {"success": False, "message": str(e)}


@hydra.main(config_path="../../conf", config_name="config")
def main(cfg: DictConfig):
    """Main function to validate data.

    Args:
        cfg: Hydra configuration
    """
    # Parse arguments
    parser = argparse.ArgumentParser(description="Validate data with selected tool.")
    parser.add_argument(
        "--tool",
        choices=["great_expectations", "pandera", "auto"],
        default="auto",
        help="Tool to use for data validation"
    )
    parser.add_argument(
        "--data_path",
        default=None,
        help="Path to the data file to validate"
    )

    args = parser.parse_args()

    # Determine data path
    data_path = args.data_path or cfg.data.train_path
    logger.info(f"Loading data from {data_path}")

    # Load data
    df = pd.read_csv(data_path)

    # Determine validation tool
    tool = args.tool
    if tool == "auto":
        # Try to determine available tool
        ge_available = check_module_installed("great_expectations")
        pa_available = check_module_installed("pandera")

        if ge_available:
            tool = "great_expectations"
        elif pa_available:
            tool = "pandera"
        else:
            logger.error("No supported validation tool found.")
            return 1

    # Run validation with selected tool
    if tool == "great_expectations":
        expectations_path = os.path.join(
            cfg.output_dir, "expectations", "default.json"
        )
        results = validate_with_great_expectations(df, expectations_path)
    else:  # pandera
        schema_path = os.path.join(
            cfg.output_dir, "schemas", "pandera_schema.json"
        )
        results = validate_with_pandera(df, schema_path)

    # Save validation results
    output_dir = os.path.join(cfg.output_dir, "validations")
    os.makedirs(output_dir, exist_ok=True)

    output_path = os.path.join(output_dir, f"{tool}_validation_results.json")

    import json
    with open(output_path, "w") as f:
        json.dump(results, f)

    logger.info(f"Validation results saved to {output_path}")

    # Return status code based on validation result
    return 0 if results.get("success", False) else 1


if __name__ == "__main__":
    main()

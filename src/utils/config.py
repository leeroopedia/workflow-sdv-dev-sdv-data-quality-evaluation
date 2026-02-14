"""Configuration loading and validation utilities."""

import logging
from pathlib import Path
from typing import Any, Dict, Optional

import yaml

logger = logging.getLogger(__name__)


def load_config(config_path: Optional[str] = None) -> Dict[str, Any]:
    """Load evaluation configuration from a YAML file.

    Args:
        config_path: Path to a YAML configuration file.
            If None, loads the default configuration from config/default.yaml.

    Returns:
        Dictionary containing the parsed configuration.

    Raises:
        FileNotFoundError: If the specified config file does not exist.
        yaml.YAMLError: If the config file contains invalid YAML.
    """
    if config_path is None:
        config_path = Path(__file__).parent.parent.parent / "config" / "default.yaml"
    else:
        config_path = Path(config_path)

    if not config_path.exists():
        raise FileNotFoundError(f"Configuration file not found: {config_path}")

    logger.info("Loading configuration from %s", config_path)

    with open(config_path, "r") as f:
        config = yaml.safe_load(f)

    return config

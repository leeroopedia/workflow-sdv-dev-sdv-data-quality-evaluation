"""Tests for the data quality evaluation pipeline."""

import pytest
import pandas as pd
from unittest.mock import MagicMock, patch

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.data.preparation import DataPreparer
from src.utils.config import load_config


class TestDataPreparer:
    """Tests for DataPreparer validation."""

    def test_validate_single_table_matching_columns(self):
        """Matching columns should pass validation."""
        metadata = MagicMock()
        metadata.to_dict.return_value = {
            "columns": {
                "col_a": {"sdtype": "numerical"},
                "col_b": {"sdtype": "categorical"},
            }
        }

        preparer = DataPreparer(metadata)

        real = pd.DataFrame({"col_a": [1, 2], "col_b": ["x", "y"]})
        synth = pd.DataFrame({"col_a": [3, 4], "col_b": ["z", "w"]})

        assert preparer.validate_data_pair(real, synth) is True

    def test_validate_single_table_mismatched_raises(self):
        """No common columns should raise ValueError."""
        metadata = MagicMock()
        preparer = DataPreparer(metadata)

        real = pd.DataFrame({"col_a": [1]})
        synth = pd.DataFrame({"col_x": [2]})

        with pytest.raises(ValueError, match="No common columns"):
            preparer.validate_data_pair(real, synth)

    def test_validate_multi_table_missing_table_raises(self):
        """Missing table in synthetic data should raise ValueError."""
        metadata = MagicMock()
        preparer = DataPreparer(metadata)

        real = {"table1": pd.DataFrame({"a": [1]}), "table2": pd.DataFrame({"b": [2]})}
        synth = {"table1": pd.DataFrame({"a": [3]})}

        with pytest.raises(ValueError, match="Tables missing"):
            preparer.validate_data_pair(real, synth)

    def test_validate_type_mismatch_raises(self):
        """Mixed types (DataFrame vs dict) should raise ValueError."""
        metadata = MagicMock()
        preparer = DataPreparer(metadata)

        real = pd.DataFrame({"a": [1]})
        synth = {"table1": pd.DataFrame({"a": [2]})}

        with pytest.raises(ValueError, match="same type"):
            preparer.validate_data_pair(real, synth)

    def test_get_evaluable_columns(self):
        """Should return columns matching requested sdtypes."""
        metadata = MagicMock()
        metadata.to_dict.return_value = {
            "tables": {
                "main": {
                    "columns": {
                        "age": {"sdtype": "numerical"},
                        "name": {"sdtype": "categorical"},
                        "id": {"sdtype": "id"},
                    }
                }
            }
        }

        preparer = DataPreparer(metadata)
        result = preparer.get_evaluable_columns(
            table_name="main", sdtypes=["numerical", "categorical"]
        )

        assert "age" in result
        assert "name" in result
        assert "id" not in result


class TestConfig:
    """Tests for configuration loading."""

    def test_load_default_config(self):
        """Default config should load and contain expected keys."""
        config = load_config()
        assert "data" in config
        assert "quality_report" in config
        assert "visualization" in config
        assert "output" in config

    def test_load_missing_config_raises(self):
        """Non-existent config path should raise FileNotFoundError."""
        with pytest.raises(FileNotFoundError):
            load_config("/nonexistent/config.yaml")

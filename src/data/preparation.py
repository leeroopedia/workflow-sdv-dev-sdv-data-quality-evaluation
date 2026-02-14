"""Data preparation utilities for ensuring evaluation-ready data."""

import logging
from typing import Dict, List, Optional, Union

import pandas as pd
from sdv.metadata.metadata import Metadata

logger = logging.getLogger(__name__)


class DataPreparer:
    """Validates and prepares real and synthetic data for evaluation.

    Ensures column schemas match between real and synthetic data and that
    metadata accurately describes both datasets.

    Args:
        metadata: SDV Metadata object describing the data schema.
    """

    def __init__(self, metadata: Metadata):
        self.metadata = metadata

    def validate_data_pair(
        self,
        real_data: Union[pd.DataFrame, Dict[str, pd.DataFrame]],
        synthetic_data: Union[pd.DataFrame, Dict[str, pd.DataFrame]],
    ) -> bool:
        """Validate that real and synthetic data have compatible schemas.

        Args:
            real_data: The real dataset.
            synthetic_data: The synthetic dataset.

        Returns:
            True if data schemas are compatible.

        Raises:
            ValueError: If schemas are incompatible.
        """
        if isinstance(real_data, dict) and isinstance(synthetic_data, dict):
            return self._validate_multi_table(real_data, synthetic_data)
        elif isinstance(real_data, pd.DataFrame) and isinstance(synthetic_data, pd.DataFrame):
            return self._validate_single_table(real_data, synthetic_data)
        else:
            raise ValueError(
                "real_data and synthetic_data must be the same type "
                "(both DataFrames or both dicts of DataFrames)."
            )

    def _validate_single_table(
        self, real_data: pd.DataFrame, synthetic_data: pd.DataFrame
    ) -> bool:
        """Validate single-table data compatibility."""
        real_cols = set(real_data.columns)
        synth_cols = set(synthetic_data.columns)

        missing_in_synth = real_cols - synth_cols
        extra_in_synth = synth_cols - real_cols

        if missing_in_synth:
            logger.warning(
                "Columns in real data but missing from synthetic: %s", missing_in_synth
            )
        if extra_in_synth:
            logger.warning(
                "Extra columns in synthetic data: %s", extra_in_synth
            )

        common_cols = real_cols & synth_cols
        if not common_cols:
            raise ValueError("No common columns between real and synthetic data.")

        logger.info("Validation passed: %d common columns", len(common_cols))
        return True

    def _validate_multi_table(
        self,
        real_data: Dict[str, pd.DataFrame],
        synthetic_data: Dict[str, pd.DataFrame],
    ) -> bool:
        """Validate multi-table data compatibility."""
        real_tables = set(real_data.keys())
        synth_tables = set(synthetic_data.keys())

        missing_tables = real_tables - synth_tables
        if missing_tables:
            raise ValueError(
                f"Tables missing from synthetic data: {missing_tables}"
            )

        for table_name in real_tables & synth_tables:
            logger.info("Validating table '%s'...", table_name)
            self._validate_single_table(real_data[table_name], synthetic_data[table_name])

        logger.info("Multi-table validation passed: %d tables", len(real_tables & synth_tables))
        return True

    def get_evaluable_columns(
        self,
        table_name: Optional[str] = None,
        sdtypes: Optional[List[str]] = None,
    ) -> List[str]:
        """Get column names that can be evaluated or visualized.

        Args:
            table_name: Table name for multi-table metadata.
                If None, uses the default single-table name.
            sdtypes: Filter columns by semantic data types.
                E.g., ["numerical", "categorical", "datetime", "boolean"].
                If None, returns all columns.

        Returns:
            List of column names matching the criteria.
        """
        metadata_dict = self.metadata.to_dict()

        if "tables" in metadata_dict:
            if table_name is None:
                table_name = list(metadata_dict["tables"].keys())[0]
            columns = metadata_dict["tables"][table_name].get("columns", {})
        else:
            columns = metadata_dict.get("columns", {})

        result = []
        for col_name, col_info in columns.items():
            col_sdtype = col_info.get("sdtype", "")
            if sdtypes is None or col_sdtype in sdtypes:
                result.append(col_name)

        return result

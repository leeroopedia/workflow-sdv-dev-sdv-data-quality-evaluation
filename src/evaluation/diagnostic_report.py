"""Diagnostic report generation for synthetic data validation.

Wraps SDMetrics DiagnosticReport to verify that synthetic data is
structurally sound: values within expected ranges, valid categories,
and key uniqueness.
"""

import logging
from pathlib import Path
from typing import Any, Dict, Optional, Union

import pandas as pd
from sdv.evaluation.single_table import run_diagnostic as st_run_diagnostic
from sdv.evaluation.multi_table import run_diagnostic as mt_run_diagnostic
from sdv.metadata.metadata import Metadata

logger = logging.getLogger(__name__)


class DiagnosticReportGenerator:
    """Generates diagnostic reports to check synthetic data validity.

    The diagnostic report verifies:
    - Data validity: values within expected ranges, correct categories.
    - Structure: key uniqueness and referential integrity.
    - Coverage: whether synthetic data covers the full range of real data.

    Args:
        metadata: SDV Metadata describing the data schema.
        verbose: Whether to print progress during report generation.

    Example:
        >>> generator = DiagnosticReportGenerator(metadata)
        >>> report = generator.generate(real_data, synthetic_data)
        >>> print(f"Diagnostic score: {report.get_score():.2%}")
    """

    def __init__(self, metadata: Metadata, verbose: bool = True):
        self.metadata = metadata
        self.verbose = verbose
        self._report = None

    def generate(
        self,
        real_data: Union[pd.DataFrame, Dict[str, pd.DataFrame]],
        synthetic_data: Union[pd.DataFrame, Dict[str, pd.DataFrame]],
    ) -> Any:
        """Run diagnostic checks on synthetic data.

        Args:
            real_data: Original real data (DataFrame or dict of DataFrames).
            synthetic_data: Synthetic data to diagnose.

        Returns:
            DiagnosticReport object with validity and coverage scores.
        """
        logger.info("Running diagnostic report...")

        if isinstance(real_data, dict):
            self._report = mt_run_diagnostic(
                real_data, synthetic_data, self.metadata, verbose=self.verbose
            )
        else:
            self._report = st_run_diagnostic(
                real_data, synthetic_data, self.metadata, verbose=self.verbose
            )

        score = self._report.get_score()
        logger.info("Diagnostic report generated. Overall score: %.2f%%", score * 100)

        return self._report

    def get_details(self, property_name: str) -> pd.DataFrame:
        """Get detailed diagnostic scores for a specific property.

        Args:
            property_name: The diagnostic property to inspect
                (e.g., "Data Validity", "Data Structure").

        Returns:
            DataFrame with per-column diagnostic scores.
        """
        if self._report is None:
            raise ValueError("No report generated. Call generate() first.")

        return self._report.get_details(property_name)

    def get_properties(self) -> pd.DataFrame:
        """Get summary scores for each diagnostic property.

        Returns:
            DataFrame with property names and their scores.
        """
        if self._report is None:
            raise ValueError("No report generated. Call generate() first.")

        return self._report.get_properties()

    def save_report(self, output_dir: str, prefix: str = "diagnostic_report") -> Path:
        """Save diagnostic report details to CSV files.

        Args:
            output_dir: Directory to save the report files.
            prefix: Filename prefix for the saved files.

        Returns:
            Path to the output directory.
        """
        if self._report is None:
            raise ValueError("No report generated. Call generate() first.")

        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)

        properties = self.get_properties()
        properties.to_csv(output_path / f"{prefix}_properties.csv", index=False)

        for prop_name in properties["Property"].tolist():
            try:
                details = self.get_details(prop_name)
                safe_name = prop_name.lower().replace(" ", "_")
                details.to_csv(
                    output_path / f"{prefix}_{safe_name}.csv", index=False
                )
            except Exception as e:
                logger.warning("Could not save details for '%s': %s", prop_name, e)

        logger.info("Diagnostic report saved to %s", output_path)
        return output_path

"""Quality report generation for synthetic data evaluation.

Wraps SDMetrics QualityReport to measure statistical similarity between
real and synthetic data across Column Shapes and Column Pair Trends.
"""

import logging
from pathlib import Path
from typing import Any, Dict, Optional, Union

import pandas as pd
from sdv.evaluation.single_table import evaluate_quality as st_evaluate_quality
from sdv.evaluation.multi_table import evaluate_quality as mt_evaluate_quality
from sdv.metadata.metadata import Metadata

logger = logging.getLogger(__name__)


class QualityReportGenerator:
    """Generates quality reports comparing real and synthetic data.

    The quality report scores synthetic data on two categories:
    - Column Shapes: How well each column's marginal distribution matches.
    - Column Pair Trends: How well bivariate correlations are preserved.

    The overall score is the average of both category scores, on a 0-100% scale.

    Args:
        metadata: SDV Metadata describing the data schema.
        verbose: Whether to print progress during report generation.

    Example:
        >>> generator = QualityReportGenerator(metadata)
        >>> report = generator.generate(real_data, synthetic_data)
        >>> print(f"Overall quality: {report.get_score():.2%}")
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
        """Generate a quality report comparing real and synthetic data.

        Args:
            real_data: Original real data (DataFrame or dict of DataFrames).
            synthetic_data: Synthetic data to evaluate.

        Returns:
            QualityReport object with overall score and per-column metrics.
        """
        logger.info("Generating quality report...")

        if isinstance(real_data, dict):
            self._report = mt_evaluate_quality(
                real_data, synthetic_data, self.metadata, verbose=self.verbose
            )
        else:
            self._report = st_evaluate_quality(
                real_data, synthetic_data, self.metadata, verbose=self.verbose
            )

        score = self._report.get_score()
        logger.info("Quality report generated. Overall score: %.2f%%", score * 100)

        return self._report

    def get_details(self, property_name: str) -> pd.DataFrame:
        """Get detailed scores for a specific quality property.

        Args:
            property_name: One of "Column Shapes" or "Column Pair Trends".

        Returns:
            DataFrame with per-column or per-pair scores.

        Raises:
            ValueError: If no report has been generated yet.
        """
        if self._report is None:
            raise ValueError("No report generated. Call generate() first.")

        return self._report.get_details(property_name)

    def get_properties(self) -> pd.DataFrame:
        """Get summary scores for each quality property.

        Returns:
            DataFrame with property names and their average scores.
        """
        if self._report is None:
            raise ValueError("No report generated. Call generate() first.")

        return self._report.get_properties()

    def save_report(self, output_dir: str, prefix: str = "quality_report") -> Path:
        """Save report details to CSV files.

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

        for prop_name in ["Column Shapes", "Column Pair Trends"]:
            try:
                details = self.get_details(prop_name)
                safe_name = prop_name.lower().replace(" ", "_")
                details.to_csv(
                    output_path / f"{prefix}_{safe_name}.csv", index=False
                )
            except Exception as e:
                logger.warning("Could not save details for '%s': %s", prop_name, e)

        logger.info("Report saved to %s", output_path)
        return output_path

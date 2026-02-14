"""Column pair relationship visualization for real vs. synthetic data.

Generates bivariate comparison plots showing how relationships between
column pairs are preserved in synthetic data.
"""

import logging
from itertools import combinations
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Union

import pandas as pd
from sdv.evaluation.single_table import get_column_pair_plot as st_get_column_pair_plot
from sdv.evaluation.multi_table import get_column_pair_plot as mt_get_column_pair_plot
from sdv.metadata.metadata import Metadata

logger = logging.getLogger(__name__)


class PairPlotter:
    """Creates column pair relationship comparison plots.

    Automatically selects the appropriate plot type based on column sdtypes:
    - "scatter" for two numerical/datetime columns
    - "heatmap" for two categorical/boolean columns
    - "box" for mixed types

    Args:
        metadata: SDV Metadata describing the data schema.

    Example:
        >>> plotter = PairPlotter(metadata)
        >>> fig = plotter.plot(real_data, synthetic_data, column_names=["age", "income"])
        >>> fig.show()
    """

    def __init__(self, metadata: Metadata):
        self.metadata = metadata

    def plot(
        self,
        real_data: Union[pd.DataFrame, Dict[str, pd.DataFrame]],
        synthetic_data: Union[pd.DataFrame, Dict[str, pd.DataFrame]],
        column_names: List[str],
        table_name: Optional[str] = None,
        plot_type: Optional[str] = None,
        sample_size: Optional[int] = None,
    ) -> "plotly.graph_objects.Figure":
        """Create a column pair relationship plot.

        Args:
            real_data: Real data (DataFrame or dict of DataFrames).
            synthetic_data: Synthetic data.
            column_names: List of exactly 2 column names to compare.
            table_name: Table name (required for multi-table data).
            plot_type: Override plot type ("scatter", "heatmap", "box", "violin").
                If None, auto-detects from column sdtypes.
            sample_size: Number of points to plot. If None, uses all data.

        Returns:
            Plotly Figure with the bivariate comparison.
        """
        if len(column_names) != 2:
            raise ValueError("column_names must contain exactly 2 column names.")

        logger.info("Creating pair plot for %s", column_names)

        if isinstance(real_data, dict):
            if table_name is None:
                raise ValueError("table_name is required for multi-table data.")
            fig = mt_get_column_pair_plot(
                real_data, synthetic_data, self.metadata,
                table_name=table_name,
                column_names=column_names,
                plot_type=plot_type,
                sample_size=sample_size,
            )
        else:
            fig = st_get_column_pair_plot(
                real_data, synthetic_data, self.metadata,
                column_names=column_names,
                plot_type=plot_type,
                sample_size=sample_size,
            )

        return fig

    def plot_all_pairs(
        self,
        real_data: Union[pd.DataFrame, Dict[str, pd.DataFrame]],
        synthetic_data: Union[pd.DataFrame, Dict[str, pd.DataFrame]],
        column_names: Optional[List[str]] = None,
        table_name: Optional[str] = None,
        max_pairs: int = 10,
        sample_size: Optional[int] = None,
        output_dir: Optional[str] = None,
    ) -> List["plotly.graph_objects.Figure"]:
        """Create pair plots for multiple column combinations.

        Args:
            real_data: Real data.
            synthetic_data: Synthetic data.
            column_names: Columns to pair. If None, uses all visualizable columns.
            table_name: Table name (for multi-table data).
            max_pairs: Maximum number of pairs to plot.
            sample_size: Number of points per plot.
            output_dir: If provided, saves plots as HTML files.

        Returns:
            List of Plotly Figure objects.
        """
        if column_names is None:
            column_names = self._get_visualizable_columns(table_name)

        pairs = list(combinations(column_names, 2))[:max_pairs]
        figures = []

        for col_a, col_b in pairs:
            try:
                fig = self.plot(
                    real_data, synthetic_data,
                    column_names=[col_a, col_b],
                    table_name=table_name,
                    sample_size=sample_size,
                )
                figures.append(fig)

                if output_dir:
                    out_path = Path(output_dir)
                    out_path.mkdir(parents=True, exist_ok=True)
                    prefix = f"{table_name}_" if table_name else ""
                    fig.write_html(str(out_path / f"{prefix}{col_a}_vs_{col_b}.html"))

            except Exception as e:
                logger.warning("Could not plot pair (%s, %s): %s", col_a, col_b, e)

        logger.info("Generated %d pair plots", len(figures))
        return figures

    def _get_visualizable_columns(self, table_name: Optional[str] = None) -> List[str]:
        """Get columns that support pair visualization."""
        metadata_dict = self.metadata.to_dict()

        if "tables" in metadata_dict:
            if table_name is None:
                table_name = list(metadata_dict["tables"].keys())[0]
            columns = metadata_dict["tables"][table_name].get("columns", {})
        else:
            columns = metadata_dict.get("columns", {})

        visualizable_sdtypes = {"numerical", "categorical", "datetime", "boolean"}
        return [
            name for name, info in columns.items()
            if info.get("sdtype") in visualizable_sdtypes
        ]

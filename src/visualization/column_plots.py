"""Single-column distribution visualization for real vs. synthetic data.

Generates side-by-side histograms (numerical/datetime) or bar charts
(categorical/boolean) comparing individual column distributions.
"""

import logging
from pathlib import Path
from typing import Dict, List, Optional, Union

import pandas as pd
from sdv.evaluation.single_table import get_column_plot as st_get_column_plot
from sdv.evaluation.multi_table import get_column_plot as mt_get_column_plot
from sdv.metadata.metadata import Metadata

logger = logging.getLogger(__name__)


class ColumnPlotter:
    """Creates column distribution comparison plots.

    Automatically selects the appropriate plot type based on column sdtype:
    - "distplot" for numerical and datetime columns
    - "bar" for categorical and boolean columns

    Args:
        metadata: SDV Metadata describing the data schema.

    Example:
        >>> plotter = ColumnPlotter(metadata)
        >>> fig = plotter.plot(real_data, synthetic_data, column_name="age")
        >>> fig.show()
    """

    def __init__(self, metadata: Metadata):
        self.metadata = metadata

    def plot(
        self,
        real_data: Union[pd.DataFrame, Dict[str, pd.DataFrame]],
        synthetic_data: Union[pd.DataFrame, Dict[str, pd.DataFrame]],
        column_name: str,
        table_name: Optional[str] = None,
        plot_type: Optional[str] = None,
    ) -> "plotly.graph_objects.Figure":
        """Create a column distribution comparison plot.

        Args:
            real_data: Real data (DataFrame or dict of DataFrames).
            synthetic_data: Synthetic data.
            column_name: Name of the column to visualize.
            table_name: Table name (required for multi-table data).
            plot_type: Override plot type ("bar" or "distplot").
                If None, auto-detects from column sdtype.

        Returns:
            Plotly Figure with the distribution comparison.
        """
        logger.info("Creating column plot for '%s'", column_name)

        if isinstance(real_data, dict):
            if table_name is None:
                raise ValueError(
                    "table_name is required for multi-table data."
                )
            fig = mt_get_column_plot(
                real_data, synthetic_data, self.metadata,
                table_name=table_name,
                column_name=column_name,
                plot_type=plot_type,
            )
        else:
            fig = st_get_column_plot(
                real_data, synthetic_data, self.metadata,
                column_name=column_name,
                plot_type=plot_type,
            )

        return fig

    def plot_all(
        self,
        real_data: Union[pd.DataFrame, Dict[str, pd.DataFrame]],
        synthetic_data: Union[pd.DataFrame, Dict[str, pd.DataFrame]],
        column_names: Optional[List[str]] = None,
        table_name: Optional[str] = None,
        output_dir: Optional[str] = None,
    ) -> List["plotly.graph_objects.Figure"]:
        """Create distribution plots for multiple columns.

        Args:
            real_data: Real data.
            synthetic_data: Synthetic data.
            column_names: Columns to plot. If None, plots all visualizable columns.
            table_name: Table name (for multi-table data).
            output_dir: If provided, saves plots as HTML files to this directory.

        Returns:
            List of Plotly Figure objects.
        """
        if column_names is None:
            column_names = self._get_visualizable_columns(table_name)

        figures = []
        for col_name in column_names:
            try:
                fig = self.plot(
                    real_data, synthetic_data, col_name,
                    table_name=table_name,
                )
                figures.append(fig)

                if output_dir:
                    out_path = Path(output_dir)
                    out_path.mkdir(parents=True, exist_ok=True)
                    prefix = f"{table_name}_" if table_name else ""
                    fig.write_html(str(out_path / f"{prefix}{col_name}_distribution.html"))

            except Exception as e:
                logger.warning("Could not plot column '%s': %s", col_name, e)

        logger.info("Generated %d column plots", len(figures))
        return figures

    def _get_visualizable_columns(self, table_name: Optional[str] = None) -> List[str]:
        """Get columns that support visualization."""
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

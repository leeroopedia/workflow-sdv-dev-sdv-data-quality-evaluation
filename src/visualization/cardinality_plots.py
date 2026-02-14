"""Cardinality visualization for multi-table parent-child relationships.

Compares the distribution of child rows per parent row between real and
synthetic data to verify hierarchical sampling fidelity.
"""

import logging
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import pandas as pd
from sdv.evaluation.multi_table import get_cardinality_plot
from sdv.metadata.metadata import Metadata

logger = logging.getLogger(__name__)


class CardinalityPlotter:
    """Creates cardinality distribution comparison plots for multi-table data.

    Compares how many child rows exist per parent row in real vs. synthetic
    data, verifying that hierarchical relationships are realistically preserved.

    Args:
        metadata: SDV Metadata describing the multi-table schema and relationships.

    Example:
        >>> plotter = CardinalityPlotter(metadata)
        >>> fig = plotter.plot(
        ...     real_data, synthetic_data,
        ...     child_table_name="orders",
        ...     parent_table_name="customers",
        ...     child_foreign_key="customer_id",
        ... )
        >>> fig.show()
    """

    def __init__(self, metadata: Metadata):
        self.metadata = metadata

    def plot(
        self,
        real_data: Dict[str, pd.DataFrame],
        synthetic_data: Dict[str, pd.DataFrame],
        child_table_name: str,
        parent_table_name: str,
        child_foreign_key: str,
        plot_type: str = "bar",
    ) -> "plotly.graph_objects.Figure":
        """Create a cardinality distribution comparison plot.

        Args:
            real_data: Dict mapping table names to real DataFrames.
            synthetic_data: Dict mapping table names to synthetic DataFrames.
            child_table_name: Name of the child table.
            parent_table_name: Name of the parent table.
            child_foreign_key: Foreign key column in the child table.
            plot_type: Plot type - "bar" or "distplot". Defaults to "bar".

        Returns:
            Plotly Figure comparing cardinality distributions.
        """
        logger.info(
            "Creating cardinality plot: %s -> %s (FK: %s)",
            child_table_name, parent_table_name, child_foreign_key,
        )

        fig = get_cardinality_plot(
            real_data=real_data,
            synthetic_data=synthetic_data,
            child_table_name=child_table_name,
            parent_table_name=parent_table_name,
            child_foreign_key=child_foreign_key,
            metadata=self.metadata,
            plot_type=plot_type,
        )

        return fig

    def plot_all_relationships(
        self,
        real_data: Dict[str, pd.DataFrame],
        synthetic_data: Dict[str, pd.DataFrame],
        plot_type: str = "bar",
        output_dir: Optional[str] = None,
    ) -> List["plotly.graph_objects.Figure"]:
        """Create cardinality plots for all relationships in metadata.

        Args:
            real_data: Dict of real DataFrames.
            synthetic_data: Dict of synthetic DataFrames.
            plot_type: Plot type for all plots.
            output_dir: If provided, saves plots as HTML files.

        Returns:
            List of Plotly Figure objects.
        """
        relationships = self._get_relationships()
        figures = []

        for child_table, parent_table, foreign_key in relationships:
            try:
                fig = self.plot(
                    real_data, synthetic_data,
                    child_table_name=child_table,
                    parent_table_name=parent_table,
                    child_foreign_key=foreign_key,
                    plot_type=plot_type,
                )
                figures.append(fig)

                if output_dir:
                    out_path = Path(output_dir)
                    out_path.mkdir(parents=True, exist_ok=True)
                    fig.write_html(
                        str(out_path / f"cardinality_{child_table}_{parent_table}.html")
                    )

            except Exception as e:
                logger.warning(
                    "Could not plot cardinality for %s -> %s: %s",
                    child_table, parent_table, e,
                )

        logger.info("Generated %d cardinality plots", len(figures))
        return figures

    def _get_relationships(self) -> List[Tuple[str, str, str]]:
        """Extract parent-child relationships from metadata.

        Returns:
            List of (child_table, parent_table, foreign_key) tuples.
        """
        metadata_dict = self.metadata.to_dict()
        relationships = metadata_dict.get("relationships", [])

        result = []
        for rel in relationships:
            result.append((
                rel["child_table_name"],
                rel["parent_table_name"],
                rel["child_foreign_key"],
            ))

        return result

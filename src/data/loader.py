"""Data loading utilities for real and synthetic data."""

import logging
from typing import Any, Dict, Optional, Tuple, Union

import pandas as pd
from sdv.datasets.demo import download_demo
from sdv.metadata.metadata import Metadata
from sdv.single_table import GaussianCopulaSynthesizer

logger = logging.getLogger(__name__)


class DataLoader:
    """Loads real data and generates synthetic data for evaluation.

    This class handles downloading demo datasets from SDV's public bucket
    and optionally generating synthetic data using a specified synthesizer.

    Args:
        modality: Data modality - "single_table", "multi_table", or "sequential".
        dataset_name: Name of the demo dataset to download.

    Example:
        >>> loader = DataLoader(modality="single_table", dataset_name="fake_hotel_guests")
        >>> real_data, synthetic_data, metadata = loader.load_and_synthesize(num_rows=500)
    """

    def __init__(self, modality: str = "single_table", dataset_name: str = "fake_hotel_guests"):
        self.modality = modality
        self.dataset_name = dataset_name
        self._real_data: Optional[Union[pd.DataFrame, Dict[str, pd.DataFrame]]] = None
        self._metadata: Optional[Metadata] = None

    def load_real_data(self) -> Tuple[Union[pd.DataFrame, Dict[str, pd.DataFrame]], Metadata]:
        """Download and return the real demo dataset with metadata.

        Returns:
            Tuple of (data, metadata) where data is a DataFrame (single-table)
            or dict of DataFrames (multi-table).
        """
        logger.info(
            "Downloading demo dataset '%s' with modality '%s'",
            self.dataset_name,
            self.modality,
        )
        data, metadata = download_demo(
            modality=self.modality,
            dataset_name=self.dataset_name,
        )
        self._real_data = data
        self._metadata = metadata

        if isinstance(data, dict):
            total_rows = sum(len(df) for df in data.values())
            logger.info(
                "Loaded %d tables with %d total rows", len(data), total_rows
            )
        else:
            logger.info("Loaded %d rows", len(data))

        return data, metadata

    def generate_synthetic_data(
        self,
        real_data: Optional[Union[pd.DataFrame, Dict[str, pd.DataFrame]]] = None,
        metadata: Optional[Metadata] = None,
        num_rows: int = 500,
        synthesizer_type: str = "GaussianCopula",
    ) -> Union[pd.DataFrame, Dict[str, pd.DataFrame]]:
        """Generate synthetic data from real data using an SDV synthesizer.

        This is a convenience method for quickly producing synthetic data
        to evaluate. For production use, bring your own pre-generated
        synthetic data.

        Args:
            real_data: The real data to fit the synthesizer on.
                Uses cached data from load_real_data() if None.
            metadata: Metadata describing the data.
                Uses cached metadata from load_real_data() if None.
            num_rows: Number of synthetic rows to generate.
            synthesizer_type: Type of synthesizer to use. Currently supports
                "GaussianCopula" for single-table data.

        Returns:
            Synthetic data as a DataFrame or dict of DataFrames.
        """
        real_data = real_data if real_data is not None else self._real_data
        metadata = metadata if metadata is not None else self._metadata

        if real_data is None or metadata is None:
            raise ValueError(
                "No data available. Call load_real_data() first or provide data and metadata."
            )

        if self.modality == "single_table":
            return self._generate_single_table(real_data, metadata, num_rows, synthesizer_type)
        else:
            raise NotImplementedError(
                f"Automatic synthesis for modality '{self.modality}' is not yet supported. "
                "Please provide pre-generated synthetic data."
            )

    def _generate_single_table(
        self,
        real_data: pd.DataFrame,
        metadata: Metadata,
        num_rows: int,
        synthesizer_type: str,
    ) -> pd.DataFrame:
        """Generate single-table synthetic data."""
        logger.info("Fitting %s synthesizer on real data...", synthesizer_type)

        if synthesizer_type == "GaussianCopula":
            synthesizer = GaussianCopulaSynthesizer(metadata)
        else:
            raise ValueError(f"Unsupported synthesizer type: {synthesizer_type}")

        synthesizer.fit(real_data)
        logger.info("Sampling %d synthetic rows...", num_rows)
        synthetic_data = synthesizer.sample(num_rows=num_rows)
        logger.info("Synthetic data generated: %d rows", len(synthetic_data))

        return synthetic_data

    def load_and_synthesize(
        self, num_rows: int = 500, synthesizer_type: str = "GaussianCopula"
    ) -> Tuple[Union[pd.DataFrame, Dict[str, pd.DataFrame]], Union[pd.DataFrame, Dict[str, pd.DataFrame]], Metadata]:
        """Load real data and generate synthetic data in one step.

        Args:
            num_rows: Number of synthetic rows to generate.
            synthesizer_type: Type of synthesizer to use.

        Returns:
            Tuple of (real_data, synthetic_data, metadata).
        """
        real_data, metadata = self.load_real_data()
        synthetic_data = self.generate_synthetic_data(
            real_data=real_data,
            metadata=metadata,
            num_rows=num_rows,
            synthesizer_type=synthesizer_type,
        )
        return real_data, synthetic_data, metadata

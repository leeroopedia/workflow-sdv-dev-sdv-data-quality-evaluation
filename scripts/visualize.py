#!/usr/bin/env python3
"""Generate visualization plots comparing real and synthetic data.

Creates column distribution plots, column pair relationship plots,
and optionally cardinality plots for multi-table data.

Usage:
    python scripts/visualize.py --real data/real.csv --synthetic data/synthetic.csv --metadata data/metadata.json
    python scripts/visualize.py --real data/real.csv --synthetic data/synthetic.csv --metadata data/metadata.json --columns age income
    python scripts/visualize.py --help
"""

import argparse
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

import pandas as pd
from sdv.metadata.metadata import Metadata

from src.visualization.column_plots import ColumnPlotter
from src.visualization.pair_plots import PairPlotter

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--real",
        type=str,
        required=True,
        help="Path to CSV file containing the real data.",
    )
    parser.add_argument(
        "--synthetic",
        type=str,
        required=True,
        help="Path to CSV file containing the synthetic data.",
    )
    parser.add_argument(
        "--metadata",
        type=str,
        required=True,
        help="Path to SDV metadata JSON file.",
    )
    parser.add_argument(
        "--columns",
        type=str,
        nargs="+",
        default=None,
        help="Specific columns to visualize. If omitted, all visualizable columns are used.",
    )
    parser.add_argument(
        "--output-dir",
        type=str,
        default="output/plots",
        help="Directory to save plot HTML files.",
    )
    parser.add_argument(
        "--max-pairs",
        type=int,
        default=10,
        help="Maximum number of column pairs to plot. Defaults to 10.",
    )
    parser.add_argument(
        "--sample-size",
        type=int,
        default=None,
        help="Number of data points to plot (for pair plots). Default: all.",
    )
    parser.add_argument(
        "--skip-pairs",
        action="store_true",
        help="Skip generating column pair plots.",
    )
    args = parser.parse_args()

    # Load data
    logger.info("Loading data...")
    real_data = pd.read_csv(args.real)
    synthetic_data = pd.read_csv(args.synthetic)
    metadata = Metadata.load_from_json(args.metadata)

    # Column distribution plots
    logger.info("Generating column distribution plots...")
    col_plotter = ColumnPlotter(metadata)
    col_figs = col_plotter.plot_all(
        real_data, synthetic_data,
        column_names=args.columns,
        output_dir=args.output_dir,
    )
    logger.info("Generated %d column plots", len(col_figs))

    # Column pair plots
    if not args.skip_pairs:
        logger.info("Generating column pair plots...")
        pair_plotter = PairPlotter(metadata)
        pair_figs = pair_plotter.plot_all_pairs(
            real_data, synthetic_data,
            column_names=args.columns,
            max_pairs=args.max_pairs,
            sample_size=args.sample_size,
            output_dir=args.output_dir,
        )
        logger.info("Generated %d pair plots", len(pair_figs))

    logger.info("Plots saved to %s", args.output_dir)


if __name__ == "__main__":
    main()

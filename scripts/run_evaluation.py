#!/usr/bin/env python3
"""Run the full SDV data quality evaluation pipeline.

Executes all evaluation steps: quality report, diagnostic report,
and visualizations for comparing real vs. synthetic data.

Usage:
    python scripts/run_evaluation.py
    python scripts/run_evaluation.py --config config/default.yaml
    python scripts/run_evaluation.py --dataset fake_hotel_guests --num-rows 1000
    python scripts/run_evaluation.py --help
"""

import argparse
import logging
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.data.loader import DataLoader
from src.data.preparation import DataPreparer
from src.evaluation.quality_report import QualityReportGenerator
from src.evaluation.diagnostic_report import DiagnosticReportGenerator
from src.visualization.column_plots import ColumnPlotter
from src.visualization.pair_plots import PairPlotter
from src.utils.config import load_config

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
        "--config",
        type=str,
        default=None,
        help="Path to YAML configuration file. Defaults to config/default.yaml.",
    )
    parser.add_argument(
        "--dataset",
        type=str,
        default=None,
        help="Demo dataset name (overrides config). E.g., 'fake_hotel_guests'.",
    )
    parser.add_argument(
        "--modality",
        type=str,
        choices=["single_table", "multi_table", "sequential"],
        default=None,
        help="Data modality (overrides config).",
    )
    parser.add_argument(
        "--num-rows",
        type=int,
        default=None,
        help="Number of synthetic rows to generate (overrides config).",
    )
    parser.add_argument(
        "--output-dir",
        type=str,
        default=None,
        help="Output directory for reports and plots (overrides config).",
    )
    parser.add_argument(
        "--skip-visualizations",
        action="store_true",
        help="Skip generating visualization plots.",
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        default=True,
        help="Print detailed progress (default: True).",
    )
    parser.add_argument(
        "--quiet",
        action="store_true",
        help="Suppress detailed output.",
    )
    args = parser.parse_args()

    # Load configuration
    config = load_config(args.config)

    # Apply CLI overrides
    modality = args.modality or config["data"]["modality"]
    dataset_name = args.dataset or config["data"]["dataset_name"]
    num_rows = args.num_rows or config["data"]["num_synthetic_rows"]
    output_dir = args.output_dir or config["output"]["report_dir"]
    verbose = not args.quiet

    logger.info("=" * 60)
    logger.info("SDV Data Quality Evaluation")
    logger.info("=" * 60)
    logger.info("Dataset: %s (%s)", dataset_name, modality)
    logger.info("Synthetic rows: %d", num_rows)

    # Step 1: Load and prepare data
    logger.info("-" * 40)
    logger.info("Step 1: Loading data and generating synthetic samples...")
    loader = DataLoader(modality=modality, dataset_name=dataset_name)
    real_data, synthetic_data, metadata = loader.load_and_synthesize(
        num_rows=num_rows,
    )

    # Validate data
    preparer = DataPreparer(metadata)
    preparer.validate_data_pair(real_data, synthetic_data)

    # Step 2: Generate quality report
    logger.info("-" * 40)
    logger.info("Step 2: Generating quality report...")
    quality_gen = QualityReportGenerator(metadata, verbose=verbose)
    quality_report = quality_gen.generate(real_data, synthetic_data)

    overall_score = quality_report.get_score()
    logger.info("Overall Quality Score: %.2f%%", overall_score * 100)

    if config["output"].get("export_csv", True):
        quality_gen.save_report(output_dir)

    # Step 3: Run diagnostic report
    logger.info("-" * 40)
    logger.info("Step 3: Running diagnostic report...")
    diag_gen = DiagnosticReportGenerator(metadata, verbose=verbose)
    diagnostic_report = diag_gen.generate(real_data, synthetic_data)

    diag_score = diagnostic_report.get_score()
    logger.info("Diagnostic Score: %.2f%%", diag_score * 100)

    if config["output"].get("export_csv", True):
        diag_gen.save_report(output_dir)

    # Step 4-5: Generate visualizations
    if not args.skip_visualizations:
        plot_dir = config["visualization"].get("output_dir", "output/plots")

        logger.info("-" * 40)
        logger.info("Step 4: Generating column distribution plots...")
        col_plotter = ColumnPlotter(metadata)
        col_plotter.plot_all(
            real_data, synthetic_data,
            column_names=config["visualization"].get("column_names"),
            output_dir=plot_dir,
        )

        logger.info("-" * 40)
        logger.info("Step 5: Generating column pair plots...")
        pair_plotter = PairPlotter(metadata)
        pair_plotter.plot_all_pairs(
            real_data, synthetic_data,
            column_names=config["visualization"].get("column_names"),
            sample_size=config["visualization"].get("sample_size"),
            output_dir=plot_dir,
        )

    # Summary
    logger.info("=" * 60)
    logger.info("Evaluation Complete")
    logger.info("  Quality Score:    %.2f%%", overall_score * 100)
    logger.info("  Diagnostic Score: %.2f%%", diag_score * 100)
    logger.info("  Reports saved to: %s", output_dir)
    logger.info("=" * 60)


if __name__ == "__main__":
    main()

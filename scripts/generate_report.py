#!/usr/bin/env python3
"""Generate a quality or diagnostic report from pre-existing data files.

Use this script when you already have real and synthetic data saved as
CSV files, rather than generating synthetic data on-the-fly.

Usage:
    python scripts/generate_report.py --real data/real.csv --synthetic data/synthetic.csv --metadata data/metadata.json
    python scripts/generate_report.py --real data/real.csv --synthetic data/synthetic.csv --metadata data/metadata.json --report-type diagnostic
    python scripts/generate_report.py --help
"""

import argparse
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

import pandas as pd
from sdv.metadata.metadata import Metadata

from src.evaluation.quality_report import QualityReportGenerator
from src.evaluation.diagnostic_report import DiagnosticReportGenerator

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
        "--report-type",
        type=str,
        choices=["quality", "diagnostic", "both"],
        default="both",
        help="Type of report to generate. Defaults to 'both'.",
    )
    parser.add_argument(
        "--output-dir",
        type=str,
        default="output/reports",
        help="Directory to save report CSV files.",
    )
    parser.add_argument(
        "--quiet",
        action="store_true",
        help="Suppress detailed output.",
    )
    args = parser.parse_args()

    verbose = not args.quiet

    # Load data
    logger.info("Loading real data from %s", args.real)
    real_data = pd.read_csv(args.real)

    logger.info("Loading synthetic data from %s", args.synthetic)
    synthetic_data = pd.read_csv(args.synthetic)

    logger.info("Loading metadata from %s", args.metadata)
    metadata = Metadata.load_from_json(args.metadata)

    # Generate reports
    if args.report_type in ("quality", "both"):
        logger.info("Generating quality report...")
        quality_gen = QualityReportGenerator(metadata, verbose=verbose)
        quality_report = quality_gen.generate(real_data, synthetic_data)
        score = quality_report.get_score()
        logger.info("Quality Score: %.2f%%", score * 100)
        quality_gen.save_report(args.output_dir)

    if args.report_type in ("diagnostic", "both"):
        logger.info("Generating diagnostic report...")
        diag_gen = DiagnosticReportGenerator(metadata, verbose=verbose)
        diagnostic_report = diag_gen.generate(real_data, synthetic_data)
        score = diagnostic_report.get_score()
        logger.info("Diagnostic Score: %.2f%%", score * 100)
        diag_gen.save_report(args.output_dir)

    logger.info("Reports saved to %s", args.output_dir)


if __name__ == "__main__":
    main()

# SDV Data Quality Evaluation

> Comprehensive evaluation of synthetic data quality through statistical reports, diagnostics, and visual comparisons using the SDV evaluation framework.

## Overview

### What is this?

A ready-to-run pipeline for measuring how well synthetic data preserves the statistical properties of real data. It takes a real dataset and its synthetic counterpart, then produces numerical scores and visual comparisons across multiple quality dimensions — column distributions, column-pair correlations, data validity, and (for multi-table data) referential cardinality.

### Why use this?

After generating synthetic data, you need evidence that it faithfully represents the original data's patterns without memorizing individual records. Manual inspection doesn't scale, and ad-hoc comparisons miss subtle issues. This workflow automates the full evaluation process and produces:

- **Quality scores** (0-100%) measuring statistical similarity across column shapes and pair-wise trends
- **Diagnostic scores** flagging structural problems like out-of-range values or invalid categories
- **Visual plots** for side-by-side distribution and correlation comparisons
- **Exportable CSV reports** for documentation, compliance reviews, or stakeholder presentations

### When to use this?

- After generating synthetic data with any SDV synthesizer
- When comparing different synthesizer configurations to pick the best one
- When validating that anonymization did not distort data distributions
- When producing evidence of synthetic data quality for compliance or governance reviews
- When identifying specific columns or relationships where synthetic quality is weakest

**Example use cases:**

- Evaluate a `GaussianCopulaSynthesizer` output against real hotel guest data
- Compare CTGAN vs. CopulaGAN quality scores to choose the better model
- Generate a quality report for a multi-table relational dataset
- Produce column-level distribution plots for a data quality review meeting

---

## Quick Start

### Prerequisites

- Python 3.10+
- Internet connection (for downloading SDV demo datasets on first run)

### Installation

```bash
git clone https://github.com/leeroopedia/workflow-sdv-dev-sdv-data-quality-evaluation.git
cd workflow-sdv-dev-sdv-data-quality-evaluation
pip install -r requirements.txt
```

### Basic Usage

```bash
# Run the full evaluation pipeline with default settings
# (downloads fake_hotel_guests demo data, generates synthetic data, evaluates)
python scripts/run_evaluation.py

# Use a specific dataset and row count
python scripts/run_evaluation.py --dataset fake_hotel_guests --num-rows 1000

# Skip visualizations for faster report generation
python scripts/run_evaluation.py --skip-visualizations

# Evaluate your own pre-existing data files
python scripts/generate_report.py \
    --real data/real.csv \
    --synthetic data/synthetic.csv \
    --metadata data/metadata.json
```

---

## Project Structure

```
workflow-sdv-dev-sdv-data-quality-evaluation/
├── README.md
├── requirements.txt
├── .gitignore
├── config/
│   └── default.yaml              # Default evaluation parameters
├── src/
│   ├── __init__.py
│   ├── data/
│   │   ├── __init__.py
│   │   ├── loader.py             # Demo data download and synthetic generation
│   │   └── preparation.py        # Schema validation and column filtering
│   ├── evaluation/
│   │   ├── __init__.py
│   │   ├── quality_report.py     # QualityReport: column shapes + pair trends
│   │   └── diagnostic_report.py  # DiagnosticReport: validity + coverage checks
│   ├── visualization/
│   │   ├── __init__.py
│   │   ├── column_plots.py       # Single-column distribution comparisons
│   │   ├── pair_plots.py         # Column pair relationship plots
│   │   └── cardinality_plots.py  # Multi-table parent-child cardinality
│   └── utils/
│       ├── __init__.py
│       └── config.py             # YAML configuration loader
├── scripts/
│   ├── run_evaluation.py         # Full pipeline entry point
│   ├── generate_report.py        # Report-only from existing CSV files
│   └── visualize.py              # Visualization-only from existing CSV files
└── tests/
    ├── __init__.py
    └── test_evaluation.py        # Unit tests for validation and config
```

**Why this structure?** This is an evaluation/benchmarking workflow, so the code is organized by evaluation concern: data loading and preparation, report generation (quality + diagnostic), and visualization (columns, pairs, cardinality). Each module is independently usable — you can generate reports without visualizations, or visualize without reports. The `scripts/` directory provides three entry points for different use cases: full pipeline, report-only, or visualization-only.

---

## Configuration

All defaults live in `config/default.yaml`. CLI arguments override config values.

### Key Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `data.modality` | Data type: `single_table`, `multi_table`, `sequential` | `single_table` |
| `data.dataset_name` | SDV demo dataset name | `fake_hotel_guests` |
| `data.num_synthetic_rows` | Rows to generate for evaluation | `500` |
| `quality_report.verbose` | Print progress during quality report | `true` |
| `diagnostic_report.verbose` | Print progress during diagnostic report | `true` |
| `visualization.output_dir` | Directory for saved plot HTML files | `output/plots` |
| `visualization.sample_size` | Subsample size for pair plots (null = all) | `null` |
| `output.report_dir` | Directory for saved report CSVs | `output/reports` |
| `output.export_csv` | Export report details to CSV | `true` |

---

## Detailed Usage

### Step-by-Step Guide

The evaluation workflow follows 6 steps:

**Step 1: Prepare real and synthetic data**

Load your data as pandas DataFrames (single-table) or dicts of DataFrames (multi-table). Both datasets must share identical column schemas. The `DataLoader` class can download SDV demo data and auto-generate synthetic samples for quick evaluation.

**Step 2: Generate quality report**

The quality report scores synthetic data on **Column Shapes** (marginal distribution similarity per column) and **Column Pair Trends** (bivariate correlation preservation). The overall score averages both categories on a 0-100% scale.

**Step 3: Run diagnostic report**

The diagnostic report checks structural validity: are synthetic values within the expected ranges? Are categorical values valid? Are keys unique? This catches issues that statistical similarity scores might miss.

**Step 4: Visualize column distributions**

Side-by-side plots compare each column's distribution. Numerical/datetime columns use histograms (`distplot`), categorical/boolean columns use bar charts. Plot type is auto-selected from column sdtype.

**Step 5: Visualize column pair relationships**

Bivariate plots show how two-column relationships are preserved. Scatter plots for numerical pairs, heatmaps for categorical pairs, box plots for mixed types.

**Step 6: Analyze cardinality (multi-table only)**

For multi-table data, cardinality plots compare how many child rows exist per parent row in real vs. synthetic data, verifying that hierarchical sampling preserved realistic relationship sizes.

### Advanced Options

```bash
# Generate only diagnostic reports from your own data
python scripts/generate_report.py \
    --real data/real.csv \
    --synthetic data/synthetic.csv \
    --metadata data/metadata.json \
    --report-type diagnostic

# Visualize specific columns only
python scripts/visualize.py \
    --real data/real.csv \
    --synthetic data/synthetic.csv \
    --metadata data/metadata.json \
    --columns age room_rate has_rewards

# Limit pair plot combinations and sample size
python scripts/visualize.py \
    --real data/real.csv \
    --synthetic data/synthetic.csv \
    --metadata data/metadata.json \
    --max-pairs 5 \
    --sample-size 1000
```

---

## Development

### Running Tests

```bash
pytest tests/ -v
```

### Code Style

This project follows standard Python conventions with type hints on all function signatures.

---

## References

- [SDV Documentation](https://docs.sdv.dev/sdv) — Official SDV library docs
- [SDV GitHub Repository](https://github.com/sdv-dev/SDV) — Source code
- [SDMetrics GitHub Repository](https://github.com/sdv-dev/SDMetrics) — Underlying metrics library
- [SDV Evaluation Guide](https://docs.sdv.dev/sdv/single-table-data/evaluation) — Evaluation API reference

---

## License

This project is provided under the MIT License. The SDV library itself is licensed under the BSL-1.1.

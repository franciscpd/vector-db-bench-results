#!/bin/bash

# Benchmark Results - Complete Pipeline
# This script runs the complete data consolidation and analysis pipeline

set -e  # Exit on error

echo "============================================================"
echo "  Benchmark Results - Data Processing Pipeline"
echo "============================================================"
echo ""

# Check if poetry is available
if ! command -v poetry &> /dev/null; then
    echo "Error: Poetry is not installed or not in PATH"
    echo "Please install Poetry: https://python-poetry.org/docs/#installation"
    exit 1
fi

# Check if dependencies are installed
if ! poetry run python -c "import pandas" &> /dev/null; then
    echo "Installing dependencies..."
    poetry install
    echo ""
fi

# Step 1: Consolidate benchmark data
echo "Step 1: Consolidating benchmark data..."
echo "----------------------------------------"
poetry run python consolidate_benchmarks.py
echo ""

# Step 2: Analyze consolidated data
echo "Step 2: Analyzing consolidated data..."
echo "----------------------------------------"
poetry run python analyze_results.py
echo ""

# Step 3: Show output file info
echo "============================================================"
echo "  Pipeline Complete!"
echo "============================================================"
echo ""
echo "Output file: benchmark_results_consolidated.csv"
ls -lh benchmark_results_consolidated.csv
echo ""
echo "Next steps:"
echo "  1. Review the analysis output above"
echo "  2. Import benchmark_results_consolidated.csv to Looker"
echo "  3. Follow the guidelines in LOOKER_GUIDE.md"
echo ""


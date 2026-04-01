#!/bin/bash
echo "Starting ProposalPilot..."
echo ""

# Generate the static HTML dashboard from processed results
python scripts/generate_report.py

REPORT_PATH="$(cd "$(dirname "$0")" && pwd)/output_results/index.html"
echo ""
echo "Dashboard ready: $REPORT_PATH"
echo "Open it in your browser to view results."

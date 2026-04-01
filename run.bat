@echo off
echo Starting ProposalPilot...
echo.

REM Generate the static HTML dashboard from processed results
python scripts\generate_report.py

echo.
echo Dashboard ready: %~dp0output_results\index.html
echo Open it in your browser to view results.

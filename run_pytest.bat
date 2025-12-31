@echo off
REM Run pytest with JSON report and generate HTML report

echo.
echo ================================================
echo  IntelligentOCR_Engine - Pytest Test Suite
echo ================================================
echo.

REM Install required packages
pip install pytest pytest-json-report --quiet

REM Run pytest with JSON output
echo Running tests...
pytest tests/test_ocr_engine.py -v --json-report --json-report-file=tests/report.json

REM Generate HTML report
echo.
echo Generating HTML report...
python tests/pytest_report_generator.py

echo.
echo ================================================
echo Test execution complete!
echo ================================================
echo.
echo Results:
echo   - JSON Report: tests/report.json
echo   - HTML Report: tests/TEST_REPORT.html
echo.
echo Open tests/TEST_REPORT.html in your browser to view results.
echo.
pause
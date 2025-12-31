"""
Pytest configuration and fixtures
Excludes scenario folders from test discovery
Generates comprehensive HTML reports
"""

import pytest
import json
from datetime import datetime
from pathlib import Path

collect_ignore_glob = ['scenario_*/*']

@pytest.fixture(scope="session")
def test_results():
    """Fixture to store test results for report generation"""
    return {
        "test_run_date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "scenarios": [],
        "overall": {
            "total_tests": 0,
            "passed": 0,
            "failed": 0,
            "success_rate": "0%"
        }
    }
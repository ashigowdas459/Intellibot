"""
Generate beautiful HTML reports from pytest results
Compatible with TEST_REPORT_v1.html style
"""

import json
import re
from datetime import datetime
from pathlib import Path


def generate_html_report(json_results_path, html_output_path):
    """Generate HTML report from pytest JSON results"""
    
    try:
        with open(json_results_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except FileNotFoundError:
        print(f"❌ Error: {json_results_path} not found!")
        return False
    except json.JSONDecodeError:
        print(f"❌ Error: Invalid JSON in {json_results_path}")
        return False
    
    # Calculate statistics
    total_tests = len(data.get('tests', []))
    passed_tests = sum(1 for t in data.get('tests', []) if t.get('outcome') == 'passed')
    failed_tests = sum(1 for t in data.get('tests', []) if t.get('outcome') == 'failed')
    skipped_tests = sum(1 for t in data.get('tests', []) if t.get('outcome') == 'skipped')
    
    success_rate = f"{(passed_tests / total_tests * 100):.1f}%" if total_tests > 0 else "0%"
    
    # Generate test case rows
    test_rows = ""
    for i, test in enumerate(data.get('tests', []), 1):
        outcome = test.get('outcome', 'unknown')
        status_icon = '✓' if outcome == 'passed' else '✗'
        status_badge = 'passed' if outcome == 'passed' else 'failed'
        
        test_name = test.get('nodeid', '').split('::')[-1]
        test_class = 'passed' if outcome == 'passed' else 'failed'
        
        # Extract expected vs actual from test data if available
        message = test.get('call', {}).get('longrepr', test.get('outcome', ''))
        
        test_rows += f"""
            <div class="test-case {test_class}">
                <div class="test-header">
                    <div class="test-status">{status_icon}</div>
                    <div class="test-name">Test {i}: {test_name}</div>
                    <span class="badge {status_badge}">{outcome.upper()}</span>
                </div>
                <div class="test-message">{message}</div>
                <div class="test-timestamp">Executed: {datetime.now().isoformat()}</div>
            </div>
"""
    
    html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>IntelligentOCR Test Report</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            padding: 20px;
            min-height: 100vh;
        }}
        
        .container {{
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            border-radius: 10px;
            box-shadow: 0 10px 40px rgba(0,0,0,0.2);
            overflow: hidden;
        }}
        
        .header {{
            background: linear-gradient(135deg, #1f4788 0%, #0d1f3c 100%);
            color: white;
            padding: 40px;
            text-align: center;
        }}
        
        .header h1 {{
            font-size: 2.5em;
            margin-bottom: 10px;
        }}
        
        .header p {{
            font-size: 1.1em;
            opacity: 0.9;
        }}
        
        .summary {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            padding: 40px;
            background: #f8f9fa;
            border-bottom: 2px solid #e9ecef;
        }}
        
        .summary-card {{
            background: white;
            padding: 20px;
            border-radius: 8px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            text-align: center;
        }}
        
        .summary-card h3 {{
            color: #667eea;
            font-size: 0.9em;
            text-transform: uppercase;
            margin-bottom: 10px;
            letter-spacing: 1px;
        }}
        
        .summary-card .value {{
            font-size: 2.5em;
            font-weight: bold;
            color: #333;
        }}
        
        .summary-card.passed .value {{
            color: #27ae60;
        }}
        
        .summary-card.failed .value {{
            color: #e74c3c;
        }}
        
        .summary-card.success-rate .value {{
            color: #f39c12;
        }}
        
        .content {{
            padding: 40px;
        }}
        
        .content h2 {{
            margin-bottom: 30px;
            color: #333;
            border-bottom: 2px solid #667eea;
            padding-bottom: 15px;
        }}
        
        .test-case {{
            background: white;
            border: 1px solid #e9ecef;
            border-radius: 8px;
            margin-bottom: 20px;
            padding: 20px;
            transition: all 0.3s ease;
        }}
        
        .test-case:hover {{
            box-shadow: 0 5px 20px rgba(0,0,0,0.1);
            transform: translateY(-2px);
        }}
        
        .test-case.passed {{
            border-left: 5px solid #27ae60;
        }}
        
        .test-case.failed {{
            border-left: 5px solid #e74c3c;
        }}
        
        .test-header {{
            display: flex;
            align-items: center;
            gap: 15px;
            margin-bottom: 10px;
        }}
        
        .test-status {{
            font-size: 1.5em;
            min-width: 40px;
        }}
        
        .test-name {{
            font-size: 1.2em;
            font-weight: bold;
            color: #333;
            flex: 1;
        }}
        
        .test-message {{
            color: #666;
            margin-top: 10px;
            padding-left: 40px;
            font-style: italic;
            background: #f9f9f9;
            padding: 15px;
            border-radius: 5px;
            margin-left: 10px;
        }}
        
        .test-timestamp {{
            font-size: 0.9em;
            color: #999;
            margin-top: 10px;
            padding-left: 40px;
        }}
        
        .footer {{
            background: #f8f9fa;
            padding: 20px;
            text-align: center;
            color: #666;
            border-top: 1px solid #e9ecef;
        }}
        
        .badge {{
            display: inline-block;
            padding: 5px 12px;
            border-radius: 20px;
            font-size: 0.85em;
            font-weight: bold;
        }}
        
        .badge.passed {{
            background: #d4edda;
            color: #155724;
        }}
        
        .badge.failed {{
            background: #f8d7da;
            color: #721c24;
        }}
        
        .stats {{
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 20px;
            margin-bottom: 30px;
        }}
        
        .stat-item {{
            background: #f8f9fa;
            padding: 15px;
            border-radius: 8px;
            border-left: 4px solid #667eea;
        }}
        
        .stat-item strong {{
            color: #1f4788;
            display: block;
            margin-bottom: 5px;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>Test Report: IntelligentOCR_Engine</h1>
            <p>Comprehensive Test Results and Analysis</p>
        </div>
        
        <div class="summary">
            <div class="summary-card">
                <h3>Total Tests</h3>
                <div class="value">{total_tests}</div>
            </div>
            <div class="summary-card passed">
                <h3>Passed</h3>
                <div class="value">{passed_tests}</div>
            </div>
            <div class="summary-card failed">
                <h3>Failed</h3>
                <div class="value">{failed_tests}</div>
            </div>
            <div class="summary-card success-rate">
                <h3>Success Rate</h3>
                <div class="value">{success_rate}</div>
            </div>
        </div>
        
        <div class="content">
            <h2>Test Execution Details</h2>
            
            <div class="stats">
                <div class="stat-item">
                    <strong>Test Run Date:</strong>
                    {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
                </div>
                <div class="stat-item">
                    <strong>Total Scenarios:</strong>
                    {total_tests} scenarios executed
                </div>
            </div>
            
            {test_rows}
        </div>
        
        <div class="footer">
            <p>Report Generated: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}</p>
            <p>IntelligentOCR_Engine v1.0 | Comprehensive Test Suite</p>
        </div>
    </div>
</body>
</html>
"""
    
    # Write HTML file
    try:
        with open(html_output_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
        print(f"✅ HTML Report generated: {html_output_path}")
        return True
    except Exception as e:
        print(f"❌ Error writing HTML file: {str(e)}")
        return False


if __name__ == "__main__":
    # Generate report from pytest JSON output
    json_file = Path(__file__).parent / "report.json"
    html_file = Path(__file__).parent / "TEST_REPORT.html"
    
    if json_file.exists():
        generate_html_report(str(json_file), str(html_file))
    else:
        print(f"❌ Report file not found: {json_file}")
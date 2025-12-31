"""
Enhanced Test Report Generator - Creates detailed HTML Report from JSON Results
Includes Expected vs Actual output, test case rationale, and failure analysis
"""

import json
import sys
from pathlib import Path
from datetime import datetime


# Test case definitions with expected behavior
TEST_CASE_DEFINITIONS = {
    "Scenario 1: Valid Invoice - All Fields Present": {
        "type": "Positive",
        "purpose": "Validate successful extraction of complete invoice with all required fields",
        "input_characteristics": "Complete invoice data with proper formatting",
        "expected_output": {
            "invoice_id": "INV-12345",
            "date": "2025-05-15",
            "vendor_email": "support@techsolutions.com",
            "amount": "$5000.00",
            "amount_float": 5000.0,
            "status": "Verified"
        },
        "test_data": "Cloud Server Maintenance invoice from TechSolutions Inc.",
        "failure_reason": "Should NOT fail - validates happy path",
        "why_this_test": "Ensures core OCR extraction works correctly with valid data"
    },
    
    "Scenario 2: Missing Invoice ID - Should Fail": {
        "type": "Negative",
        "purpose": "Verify system correctly rejects invoices missing invoice ID",
        "input_characteristics": "Invoice with [MISSING] reference number",
        "expected_output": None,
        "test_data": "Database Optimization invoice without reference number",
        "failure_reason": "INTENDED TO FAIL - Missing required field (invoice_id)",
        "why_this_test": "Validates validation logic catches missing critical fields",
        "actual_failure_path": "extract_field() returns None → validate_data() Check 1 fails"
    },
    
    "Scenario 3: Invalid Amount Format - Should Fail": {
        "type": "Negative",
        "purpose": "Verify system rejects non-numeric amounts",
        "input_characteristics": "Amount as text: 'FIVE THOUSAND DOLLARS'",
        "expected_output": None,
        "test_data": "Security Audit invoice with textual amount",
        "failure_reason": "INTENDED TO FAIL - Invalid amount format (not currency)",
        "why_this_test": "Validates amount regex pattern and float conversion",
        "actual_failure_path": "extract_field() returns None → float() conversion fails → ValueError caught"
    },
    
    "Scenario 4: Low OCR Confidence - Flag for Review": {
        "type": "Positive (with status change)",
        "purpose": "Verify low confidence documents are flagged for manual review",
        "input_characteristics": "Valid data with confidence < 0.6",
        "expected_output": {
            "invoice_id": "INV-55555",
            "date": "2025-08-05",
            "vendor_email": "support@techsolutions.com",
            "amount": "$7500.00",
            "amount_float": 7500.0,
            "status": "Review"  # Not "Verified"
        },
        "test_data": "Network Upgrade invoice (simulated blurry document)",
        "failure_reason": "Should NOT fail extraction - only status changes to 'Review'",
        "why_this_test": "Ensures low-confidence documents are flagged, not rejected",
        "confidence_logic": "Triggers 10% of the time (simulated random confidence)"
    },
    
    "Scenario 5: Unknown Field Name - Returns None": {
        "type": "Negative",
        "purpose": "Verify system gracefully handles requests for undefined field patterns",
        "input_characteristics": "Field name 'phone_number' has no defined regex pattern",
        "expected_output": None,
        "test_data": "Text: 'Phone: 555-1234' with request for non-existent field",
        "failure_reason": "INTENDED TO RETURN NONE - Pattern not defined in FIELD_PATTERNS",
        "why_this_test": "Validates graceful handling of unsupported field types",
        "actual_failure_path": "extract_field() checks FIELD_PATTERNS dict → 'phone_number' not found → returns None"
    },
    
    "Scenario 6: Email Extraction - Multiple Formats": {
        "type": "Positive",
        "purpose": "Validate email regex pattern handles various valid formats",
        "input_characteristics": "Multiple valid and invalid email formats",
        "test_cases": [
            {
                "input": "Contact: support@techsolutions.com",
                "expected": "support@techsolutions.com",
                "reason": "Standard email format"
            },
            {
                "input": "Email: user.name@domain.co.uk",
                "expected": "user.name@domain.co.uk",
                "reason": "Email with dot in username and multi-level domain"
            },
            {
                "input": "Invalid: test@",
                "expected": None,
                "reason": "Incomplete email - missing domain"
            },
            {
                "input": "Invalid: @example.com",
                "expected": None,
                "reason": "Incomplete email - missing username"
            }
        ],
        "failure_reason": "Should NOT fail - validates comprehensive pattern matching",
        "why_this_test": "Ensures email regex [\w\.-]+@[\w\.-]+ works correctly"
    },
    
    "Scenario 7: Amount Regex Validation": {
        "type": "Positive",
        "purpose": "Validate amount regex pattern enforces strict currency format",
        "input_characteristics": "Various currency and non-currency formats",
        "test_cases": [
            {
                "input": "Total: $100",
                "expected": "$100",
                "reason": "Simple dollar amount"
            },
            {
                "input": "Cost: $1,000.00",
                "expected": "$1,000.00",
                "reason": "Amount with thousands separator and cents"
            },
            {
                "input": "Invalid: $100.1",
                "expected": None,
                "reason": "Incomplete cents - only 1 digit instead of 2"
            },
            {
                "input": "Invalid: €100.00",
                "expected": None,
                "reason": "Euro symbol - only $ accepted"
            },
            {
                "input": "Invalid: 100.00",
                "expected": None,
                "reason": "Missing $ symbol"
            }
        ],
        "regex_pattern": r"\$\d{1,3}(?:,\d{3})*(?:\.\d{2})?",
        "failure_reason": "Should NOT fail - validates regex enforces strict rules",
        "why_this_test": "Ensures only valid currency formats are accepted"
    },
    
    "Scenario 8: Date Extraction - ISO Format": {
        "type": "Positive",
        "purpose": "Validate date regex only accepts ISO format (YYYY-MM-DD)",
        "input_characteristics": "Various date formats - only ISO should match",
        "test_cases": [
            {
                "input": "Date: 2025-05-15",
                "expected": "2025-05-15",
                "reason": "Valid ISO format"
            },
            {
                "input": "Invalid: 05-15-2025",
                "expected": None,
                "reason": "US format (MM-DD-YYYY) - not ISO"
            },
            {
                "input": "Invalid: 2025/05/15",
                "expected": None,
                "reason": "Slash separator - ISO uses hyphens"
            },
            {
                "input": "Invalid: 05/15/2025",
                "expected": None,
                "reason": "US format with slashes"
            }
        ],
        "regex_pattern": r"\d{4}-\d{2}-\d{2}",
        "failure_reason": "Should NOT fail - validates strict ISO format enforcement",
        "why_this_test": "Ensures consistent date format across all documents"
    },
    
    "Scenario 9: Multiple Matches - First Match": {
        "type": "Positive",
        "purpose": "Verify re.search() returns first match, not all matches",
        "input_characteristics": "Text containing multiple matching patterns",
        "expected_output": "First match only (INV-00001)",
        "test_data": """
        Previous Invoice: INV-00001
        Current Invoice: INV-12345
        Next Invoice: INV-99999
        """,
        "failure_reason": "Should NOT fail - validates first match behavior",
        "why_this_test": "Ensures consistent behavior with multiple patterns",
        "implementation_detail": "Uses re.search() which returns first match"
    },
    
    "Scenario 10: Confidence Threshold Logic": {
        "type": "Positive",
        "purpose": "Validate confidence threshold (0.6) correctly determines status",
        "input_characteristics": "Various confidence levels",
        "test_cases": [
            {
                "confidence": 0.95,
                "expected_status": "Verified",
                "reason": ">= 0.6 threshold"
            },
            {
                "confidence": 0.60,
                "expected_status": "Verified",
                "reason": "Exactly at threshold boundary"
            },
            {
                "confidence": 0.59,
                "expected_status": "Review",
                "reason": "Just below threshold"
            },
            {
                "confidence": 0.40,
                "expected_status": "Review",
                "reason": "Well below threshold"
            }
        ],
        "threshold_rule": "confidence >= 0.6 → 'Verified' | confidence < 0.6 → 'Review'",
        "failure_reason": "Should NOT fail - validates threshold logic",
        "why_this_test": "Ensures proper classification of document confidence"
    }
}


def generate_html_report(json_file, html_file):
    """Generate detailed HTML report from test results."""
    
    try:
        # Read JSON results
        with open(json_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except FileNotFoundError:
        print(f"❌ Error: {json_file} not found!")
        return False
    except json.JSONDecodeError:
        print(f"❌ Error: Invalid JSON in {json_file}")
        return False
    except Exception as e:
        print(f"❌ Error reading {json_file}: {str(e)}")
        return False
    
    # Generate HTML content
    html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>IntelligentOCR Test Report - Detailed Analysis</title>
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
            max-width: 1400px;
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
            margin-bottom: 30px;
            overflow: hidden;
            box-shadow: 0 2px 8px rgba(0,0,0,0.08);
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
            padding: 20px;
            background: linear-gradient(135deg, #f8f9fa 0%, #ffffff 100%);
            border-bottom: 1px solid #e9ecef;
        }}
        
        .test-status {{
            font-size: 1.8em;
            min-width: 50px;
        }}
        
        .test-info {{
            flex: 1;
        }}
        
        .test-name {{
            font-size: 1.2em;
            font-weight: bold;
            color: #333;
            margin-bottom: 5px;
        }}
        
        .test-type {{
            font-size: 0.85em;
            color: #666;
        }}
        
        .badge {{
            display: inline-block;
            padding: 6px 14px;
            border-radius: 20px;
            font-size: 0.85em;
            font-weight: bold;
            margin-left: 10px;
        }}
        
        .badge.passed {{
            background: #d4edda;
            color: #155724;
        }}
        
        .badge.failed {{
            background: #f8d7da;
            color: #721c24;
        }}
        
        .badge.positive {{
            background: #d1ecf1;
            color: #0c5460;
        }}
        
        .badge.negative {{
            background: #f8d7da;
            color: #721c24;
        }}
        
        .test-body {{
            padding: 20px;
        }}
        
        .test-section {{
            margin-bottom: 20px;
            padding-bottom: 20px;
            border-bottom: 1px solid #f0f0f0;
        }}
        
        .test-section:last-child {{
            margin-bottom: 0;
            padding-bottom: 0;
            border-bottom: none;
        }}
        
        .section-title {{
            font-weight: bold;
            color: #1f4788;
            margin-bottom: 10px;
            font-size: 1em;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }}
        
        .section-content {{
            margin-left: 15px;
            color: #555;
        }}
        
        .test-message {{
            background: #f9f9f9;
            padding: 12px;
            border-radius: 5px;
            border-left: 3px solid #667eea;
            margin: 10px 0;
            font-style: italic;
        }}
        
        .test-message.success {{
            border-left-color: #27ae60;
            background: #f0fff4;
        }}
        
        .test-message.error {{
            border-left-color: #e74c3c;
            background: #fff5f5;
        }}
        
        .expected-actual {{
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 15px;
            margin-top: 10px;
        }}
        
        .expected, .actual {{
            background: #f8f9fa;
            padding: 12px;
            border-radius: 5px;
            font-family: 'Courier New', monospace;
            font-size: 0.9em;
            border: 1px solid #e9ecef;
        }}
        
        .expected {{
            border-left: 4px solid #27ae60;
        }}
        
        .actual {{
            border-left: 4px solid #0066cc;
        }}
        
        .expected-label, .actual-label {{
            font-weight: bold;
            margin-bottom: 5px;
            font-size: 0.85em;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }}
        
        .expected-label {{
            color: #27ae60;
        }}
        
        .actual-label {{
            color: #0066cc;
        }}
        
        .output-value {{
            background: white;
            padding: 8px;
            border-radius: 3px;
            word-break: break-all;
            white-space: pre-wrap;
        }}
        
        .test-timestamp {{
            font-size: 0.9em;
            color: #999;
            margin-top: 15px;
            padding-top: 15px;
            border-top: 1px solid #f0f0f0;
        }}
        
        .failure-analysis {{
            background: #fff3cd;
            border-left: 4px solid #ffc107;
            padding: 12px;
            border-radius: 5px;
            margin: 10px 0;
        }}
        
        .failure-analysis.intended {{
            background: #d1ecf1;
            border-left-color: #17a2b8;
        }}
        
        .test-rationale {{
            background: #e7f3ff;
            padding: 12px;
            border-radius: 5px;
            border-left: 4px solid #0066cc;
            font-size: 0.95em;
            margin-top: 10px;
        }}
        
        .footer {{
            background: #f8f9fa;
            padding: 20px;
            text-align: center;
            color: #666;
            border-top: 1px solid #e9ecef;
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
        
        .test-case-table {{
            width: 100%;
            border-collapse: collapse;
            margin-top: 10px;
        }}
        
        .test-case-table th,
        .test-case-table td {{
            padding: 10px;
            text-align: left;
            border-bottom: 1px solid #e9ecef;
            font-size: 0.9em;
        }}
        
        .test-case-table th {{
            background: #f8f9fa;
            font-weight: bold;
            color: #1f4788;
        }}
        
        .test-case-table tr:hover {{
            background: #f9f9f9;
        }}
        
        .positive-badge {{
            display: inline-block;
            background: #d1ecf1;
            color: #0c5460;
            padding: 3px 8px;
            border-radius: 3px;
            font-size: 0.8em;
            font-weight: bold;
        }}
        
        .negative-badge {{
            display: inline-block;
            background: #f8d7da;
            color: #721c24;
            padding: 3px 8px;
            border-radius: 3px;
            font-size: 0.8em;
            font-weight: bold;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>Test Report: IntelligentOCR_Engine</h1>
            <p>Comprehensive Test Results with Expected vs Actual Analysis</p>
        </div>
        
        <div class="summary">
            <div class="summary-card">
                <h3>Total Tests</h3>
                <div class="value">{data['overall']['total_tests']}</div>
            </div>
            <div class="summary-card passed">
                <h3>Passed</h3>
                <div class="value">{data['overall']['passed']}</div>
            </div>
            <div class="summary-card failed">
                <h3>Failed</h3>
                <div class="value">{data['overall']['failed']}</div>
            </div>
            <div class="summary-card success-rate">
                <h3>Success Rate</h3>
                <div class="value">{data['overall']['success_rate']}</div>
            </div>
        </div>
        
        <div class="content">
            <h2>Test Execution Summary</h2>
            
            <div class="stats">
                <div class="stat-item">
                    <strong>Test Run Date:</strong>
                    {data['test_run_date']}
                </div>
                <div class="stat-item">
                    <strong>Total Scenarios:</strong>
                    {len(data['scenarios'])} scenarios with detailed analysis
                </div>
            </div>
            
            <h2 style="margin-top: 40px;">Detailed Test Case Analysis</h2>
"""
    
    # Add detailed test cases
    for i, scenario in enumerate(data['scenarios'], 1):
        status = 'passed' if scenario['passed'] else 'failed'
        status_icon = '✓' if scenario['passed'] else '✗'
        scenario_name = scenario['name']
        
        # Get test definition
        test_def = TEST_CASE_DEFINITIONS.get(scenario_name, {})
        test_type = test_def.get('type', 'Unknown')
        purpose = test_def.get('purpose', 'N/A')
        failure_reason = test_def.get('failure_reason', 'N/A')
        why_test = test_def.get('why_this_test', 'N/A')
        
        # Determine if positive or negative test
        type_badge = 'positive' if 'Positive' in test_type else 'negative'
        
        html_content += f"""
            <div class="test-case {status}">
                <div class="test-header">
                    <div class="test-status">{status_icon}</div>
                    <div class="test-info">
                        <div class="test-name">
                            Test {i}: {scenario_name}
                            <span class="badge {status}">{status.upper()}</span>
                            <span class="badge {type_badge}">{test_type}</span>
                        </div>
                        <div class="test-type">{purpose}</div>
                    </div>
                </div>
                
                <div class="test-body">
                    <!-- Purpose & Rationale -->
                    <div class="test-section">
                        <div class="section-title">Test Purpose & Rationale</div>
                        <div class="test-rationale">
                            <strong>Why this test exists:</strong> {why_test}
                        </div>
                    </div>
                    
                    <!-- Failure Analysis -->
                    <div class="test-section">
                        <div class="section-title">Failure Analysis</div>
                        <div class="failure-analysis {'intended' if 'INTENDED' in failure_reason else ''}">
                            <strong>Expected Result Rationale:</strong><br/>
                            {failure_reason}
                        </div>
                    </div>
                    
                    <!-- Test Data -->
                    <div class="test-section">
                        <div class="section-title">Test Data Used</div>
                        <div class="section-content">
                            {test_def.get('test_data', scenario['message'])}
                        </div>
                    </div>
                    
                    <!-- Expected vs Actual Output -->
                    <div class="test-section">
                        <div class="section-title">Expected vs Actual Output</div>
                        <div class="expected-actual">
                            <div class="expected">
                                <div class="expected-label">Expected Output</div>
                                <div class="output-value">{json.dumps(test_def.get('expected_output', 'See test data'), indent=2)}</div>
                            </div>
                            <div class="actual">
                                <div class="actual-label">Actual Result</div>
                                <div class="output-value">{scenario['message']}</div>
                            </div>
                        </div>
                    </div>
                    
                    <!-- Test Result -->
                    <div class="test-section">
                        <div class="section-title">Result Summary</div>
                        <div class="test-message {'success' if scenario['passed'] else 'error'}">
                            {scenario['message']}
                        </div>
                    </div>
                    
                    <div class="test-timestamp">Executed: {scenario['timestamp']}</div>
                </div>
            </div>
"""
    
    html_content += f"""
        </div>
        
        <div class="footer">
            <p>Report Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
            <p>IntelligentOCR_Engine v1.0 | Comprehensive Test Suite with Expected vs Actual Analysis</p>
            <p>Test Coverage: 10 Scenarios (7 Positive, 3 Negative Tests)</p>
        </div>
    </div>
</body>
</html>
"""
    
    # Write HTML file with UTF-8 encoding
    try:
        with open(html_file, 'w', encoding='utf-8') as f:
            f.write(html_content)
        print(f"✅ Enhanced HTML Report generated: {html_file}")
        return True
    except Exception as e:
        print(f"❌ Error writing HTML file: {str(e)}")
        return False


def main():
    """Main entry point."""
    print("\n" + "="*60)
    print("Enhanced HTML Report Generator")
    print("="*60 + "\n")
    
    # Get current directory
    current_dir = Path(__file__).parent
    
    json_file = current_dir / 'TEST_SUMMARY.json'
    html_file = current_dir / 'TEST_REPORT.html'
    
    print(f"Input JSON:  {json_file}")
    print(f"Output HTML: {html_file}\n")
    
    if not json_file.exists():
        print(f"❌ Error: {json_file} does not exist!")
        print("Make sure test_runner.py has been executed first.")
        return 1
    
    if generate_html_report(str(json_file), str(html_file)):
        print(f"\n✅ Enhanced Report successfully created!")
        print(f"📂 Open in browser: {html_file}")
        print(f"\nReport includes:")
        print(f"  ✓ Test Purpose & Rationale")
        print(f"  ✓ Expected Output Definitions")
        print(f"  ✓ Actual Output Results")
        print(f"  ✓ Failure Analysis")
        print(f"  ✓ Positive/Negative Test Classification")
        print(f"  ✓ Why Each Test Exists")
        return 0
    else:
        print(f"\n❌ Failed to generate report")
        return 1


if __name__ == "__main__":
    sys.exit(main())
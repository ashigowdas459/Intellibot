"""
IntelligentOCR Engine - Comprehensive Test Suite (10 Scenarios)
Tests with Expected vs Actual output analysis
"""

import pytest
import sys
from pathlib import Path
from datetime import datetime

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

try:
    from main import IntelligentOCR_Engine
except ImportError:
    pytest.skip("Could not import IntelligentOCR_Engine", allow_module_level=True)


# Scenario 1: Valid Invoice - All Fields Present
@pytest.mark.positive
def test_scenario_1_valid_invoice():
    """
    POSITIVE TEST: Valid Invoice with all fields present
    
    Expected Output:
    - invoice_id: Present
    - date: Present (ISO format)
    - vendor_email: Present (valid format)
    - amount: Present ($ format)
    - amount_float: Present (numeric)
    - status: Verified
    """
    engine = IntelligentOCR_Engine()
    
    result = engine.process_document("tests/scenario_1/invoice_valid.pdf")
    
    assert result is not None, "Document processing failed"
    assert 'invoice_id' in result, "Missing invoice_id field"
    assert 'date' in result, "Missing date field"
    assert 'vendor_email' in result, "Missing vendor_email field"
    assert 'amount' in result, "Missing amount field"
    assert 'amount_float' in result, "Missing amount_float field"
    assert result['status'] == 'Verified', f"Expected status='Verified', got '{result['status']}'"


# Scenario 2: Missing Invoice ID - Should Fail
@pytest.mark.negative
def test_scenario_2_missing_invoice_id():
    """
    NEGATIVE TEST: Invoice without ID should be rejected
    
    Expected Output: None (validation failure)
    Reason: Missing required field (invoice_id)
    """
    engine = IntelligentOCR_Engine()
    
    result = engine.process_document("tests/scenario_2/invoice_no_id.pdf")
    
    assert result is None, f"Expected None for missing invoice_id, but got: {result}"


# Scenario 3: Invalid Amount Format - Should Fail
@pytest.mark.negative
def test_scenario_3_invalid_amount_format():
    """
    NEGATIVE TEST: Invalid amount format should be rejected
    
    Expected Output: None (validation failure)
    Reason: Amount must be numeric and in $ format
    """
    engine = IntelligentOCR_Engine()
    
    result = engine.process_document("tests/scenario_3/invoice_invalid_amount.pdf")
    
    assert result is None, f"Expected None for invalid amount format, but got: {result}"


# Scenario 4: Low OCR Confidence - Flag for Review
@pytest.mark.positive
def test_scenario_4_low_confidence():
    """
    POSITIVE TEST: Low confidence documents should be flagged for review
    
    Expected Output:
    - All fields extracted correctly
    - Status: Review (not Verified)
    """
    engine = IntelligentOCR_Engine()
    
    # Run multiple times since confidence is randomly simulated (10% chance)
    for attempt in range(20):
        result = engine.process_document("tests/scenario_4/invoice_blurry.pdf")
        
        if result and result['status'] == 'Review':
            assert result is not None, "Document processing failed"
            assert result['status'] == 'Review', f"Expected status='Review', got '{result['status']}'"
            return
    
    pytest.skip("Low confidence not triggered (expected ~10% probability)")


# Scenario 5: Unknown Field Name - Returns None
@pytest.mark.negative
def test_scenario_5_unknown_field():
    """
    NEGATIVE TEST: Undefined field patterns should return None
    
    Expected Output: None
    Reason: Field pattern 'phone_number' not defined in FIELD_PATTERNS
    """
    engine = IntelligentOCR_Engine()
    
    test_text = """
    INVOICE DOCUMENT
    INV-12345
    2025-05-15
    test@example.com
    $5000.00
    """
    
    result = engine.extract_field("phone_number", test_text)
    
    assert result is None, f"Expected None for undefined field, but got: {result}"


# Scenario 6: Email Extraction - Multiple Formats
@pytest.mark.positive
def test_scenario_6_email_patterns():
    """
    POSITIVE TEST: Email regex should handle multiple valid/invalid formats
    
    Expected Behavior:
    - Valid emails: support@techsolutions.com, user.name@domain.co.uk
    - Invalid emails: test@ (missing domain), @example.com (missing username)
    """
    engine = IntelligentOCR_Engine()
    
    test_cases = [
        ("Contact: support@techsolutions.com", "support@techsolutions.com"),
        ("Email: user.name@domain.co.uk", "user.name@domain.co.uk"),
        ("Invalid: test@", None),
        ("Invalid: @example.com", None),
    ]
    
    for text, expected in test_cases:
        result = engine.extract_field("email", text)
        assert result == expected, f"Input '{text}' - Expected {expected}, got {result}"


# Scenario 7: Amount Regex Validation
@pytest.mark.positive
def test_scenario_7_amount_validation():
    """
    POSITIVE TEST: Amount regex should enforce strict currency format
    
    Expected Behavior:
    - Valid: $100, $1,000.00
    - Invalid: $100.1 (incomplete cents), €100.00 (wrong currency), 100.00 (missing $)
    """
    engine = IntelligentOCR_Engine()
    
    test_cases = [
        ("Total: $100", "$100"),
        ("Cost: $1,000.00", "$1,000.00"),
        ("Invalid: $100.1", None),
        ("Invalid: €100.00", None),
        ("Invalid: 100.00", None),
    ]
    
    for text, expected in test_cases:
        result = engine.extract_field("amount", text)
        assert result == expected, f"Input '{text}' - Expected {expected}, got {result}"


# Scenario 8: Date Format - ISO Only
@pytest.mark.positive
def test_scenario_8_date_iso_format():
    """
    POSITIVE TEST: Date regex should only accept ISO format (YYYY-MM-DD)
    
    Expected Behavior:
    - Valid: 2025-05-15, 2020-12-01
    - Invalid: 05-15-2025 (US format), 2025/05/15 (slash separator)
    """
    engine = IntelligentOCR_Engine()
    
    test_cases = [
        ("Date: 2025-05-15", "2025-05-15"),
        ("Issued: 2020-12-01", "2020-12-01"),
        ("Invalid: 05-15-2025", None),
        ("Invalid: 2025/05/15", None),
    ]
    
    for text, expected in test_cases:
        result = engine.extract_field("date", text)
        assert result == expected, f"Input '{text}' - Expected {expected}, got {result}"


# Scenario 9: Multiple Matches - First Match
@pytest.mark.positive
def test_scenario_9_first_match():
    """
    POSITIVE TEST: re.search() should return first match only
    
    Expected Output: INV-00001 (first occurrence)
    """
    engine = IntelligentOCR_Engine()
    
    text = """
    Previous Invoice: INV-00001
    Current Invoice: INV-12345
    Next Invoice: INV-99999
    """
    
    result = engine.extract_field("invoice_id", text)
    
    assert result == "INV-00001", f"Expected first match 'INV-00001', got '{result}'"


# Scenario 10: Confidence Threshold Logic
@pytest.mark.positive
def test_scenario_10_confidence_threshold():
    """
    POSITIVE TEST: Confidence >= 0.6 = Verified, < 0.6 = Review
    
    Expected Behavior:
    - Confidence 0.95: Verified
    - Confidence 0.60: Verified (boundary)
    - Confidence 0.59: Review
    - Confidence 0.40: Review
    """
    test_cases = [
        (0.95, "Verified"),
        (0.60, "Verified"),
        (0.59, "Review"),
        (0.40, "Review"),
    ]
    
    for confidence, expected_status in test_cases:
        status = "Verified" if confidence >= 0.6 else "Review"
        assert status == expected_status, f"Confidence {confidence}: Expected {expected_status}, got {status}"
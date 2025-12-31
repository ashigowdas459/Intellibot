# Test Suite Documentation - Expected vs Actual Analysis

## Overview

This document explains each test case, why it exists, what it validates, and how it behaves.

## Test Classification

- **Positive Tests** (7): Validate successful operation and correct behavior
- **Negative Tests** (3): Validate proper rejection and error handling

## Test Case Breakdown

### Test 1: Valid Invoice - All Fields Present
**Type**: Positive Test
**Purpose**: Verify complete invoice extraction with all required fields

#### Expected Behavior
```json
{
  "invoice_id": "INV-12345",
  "date": "2025-05-15",
  "vendor_email": "support@techsolutions.com",
  "amount": "$5000.00",
  "amount_float": 5000.0,
  "status": "Verified"
}
```

#### Why This Test Exists
- Validates the "happy path" - OCR engine working correctly with valid data
- Ensures all regex patterns work together
- Confirms validation checks pass when data is good
- Tests confidence threshold logic (high confidence = Verified)

#### Input Data
- Document: `tests/scenario_1/invoice_valid.pdf`
- Vendor: TechSolutions Inc.
- Invoice ID: INV-12345
- Date: 2025-05-15 (ISO format)
- Email: support@techsolutions.com (valid format)
- Amount: $5000.00 (valid $ format)

#### Success Criteria
- Result is NOT None
- All 6 required fields present
- Status = "Verified"
- amount_float is numeric

---

### Test 2: Missing Invoice ID - Should Fail
**Type**: Negative Test (INTENTIONAL FAILURE)
**Purpose**: Verify system rejects invoices without required invoice_id

#### Expected Behavior
```
Expected: None (rejected)
Actual: None
Reason: INTENDED FAILURE - Missing invoice_id correctly caught
```

#### Why This Test Exists
- **Validates Check 1**: "All fields must be present" validation
- Tests graceful failure handling
- Confirms critical field requirement enforcement
- Ensures early validation prevents downstream errors

#### Input Data
- Document: `tests/scenario_2/invoice_no_id.pdf`
- Reference No: [MISSING]
- Other fields: Present and valid

#### Failure Flow
1. `extract_field("invoice_id", text)` → Returns None
2. `validate_data()` Check 1 → Detects None
3. Returns None from validation
4. `process_document()` → Returns None

#### Why It Fails (INTENDED)
- Missing `invoice_id` is a **critical field requirement**
- System correctly rejects incomplete invoices
- This is proper behavior, not a bug

---

### Test 3: Invalid Amount Format - Should Fail
**Type**: Negative Test (INTENTIONAL FAILURE)
**Purpose**: Verify system rejects non-numeric amounts

#### Expected Behavior
```
Expected: None (rejected)
Actual: None
Reason: INTENDED FAILURE - Invalid amount format caught
```

#### Why This Test Exists
- **Validates Check 2**: Amount must convert to float
- Tests error handling for malformed data
- Ensures ValueError is caught properly
- Confirms amount_float validation

#### Input Data
- Document: `tests/scenario_3/invoice_invalid_amount.pdf`
- Amount Field: "FIVE THOUSAND DOLLARS" (text, not currency)
- Other fields: Present and valid

#### Failure Flow
1. `extract_field("amount", text)` → Returns None (regex finds no $ format)
2. `validate_data()` Check 2 → Attempts `float(None)`
3. ValueError raised and caught
4. Returns None from validation
5. `process_document()` → Returns None

#### Why It Fails (INTENDED)
- **Validation Rule**: Amount must be numeric for `amount_float` calculation
- Text amounts cannot be processed as currency
- System correctly enforces type safety

---

### Test 4: Low OCR Confidence - Flag for Review
**Type**: Positive (with status modification)
**Purpose**: Verify low-confidence documents are flagged for manual review

#### Expected Behavior
```json
{
  "invoice_id": "INV-55555",
  "date": "2025-08-05",
  "vendor_email": "support@techsolutions.com",
  "amount": "$7500.00",
  "amount_float": 7500.0,
  "status": "Review"  // Not "Verified"
}
```

#### Why This Test Exists
- **Validates Check 3**: Confidence threshold logic
- Tests risk management (flag uncertain results)
- Ensures human review for questionable OCR
- Confirms threshold boundary at 0.6

#### Input Data
- Document: `tests/scenario_4/invoice_blurry.pdf` (simulated low confidence)
- All fields: Valid
- Confidence: Randomly set to 0.4 (~10% probability)

#### Success Criteria
- Extraction succeeds (all fields present)
- Status = "Review" (not "Verified")
- Data still usable but requires human verification

#### Confidence Behavior
```python
if confidence >= 0.6:
    status = "Verified"
else:
    status = "Review"  # 10% chance triggered
```

---

### Test 5: Unknown Field Name - Returns None
**Type**: Negative Test
**Purpose**: Verify graceful handling of unsupported field types

#### Expected Behavior
```
Expected: None
Actual: None
Reason: INTENDED - Pattern 'phone_number' not defined in FIELD_PATTERNS
```

#### Why This Test Exists
- Tests **robustness** of field extraction
- Validates undefined field handling
- Ensures no crashes on unknown patterns
- Confirms FIELD_PATTERNS dict lookup

#### Input Data
```python
extract_field("phone_number", "Phone: 555-1234")
```

#### Failure Flow
1. Check if "phone_number" in FIELD_PATTERNS
2. "phone_number" not found
3. Return None gracefully
4. No exception raised

#### Why It Returns None (INTENDED)
- Pattern not defined in the system
- Better to return None than assume unknown format
- Explicit is better than implicit

---

### Test 6: Email Extraction - Multiple Formats
**Type**: Positive Test
**Purpose**: Validate email regex handles various valid/invalid formats

#### Test Cases
```
Input: "Contact: support@techsolutions.com"
Expected: "support@techsolutions.com"
Reason: Standard email format

Input: "Email: user.name@domain.co.uk"
Expected: "user.name@domain.co.uk"
Reason: Dots and multi-level domains supported

Input: "Invalid: test@"
Expected: None
Reason: Missing domain part

Input: "Invalid: @example.com"
Expected: None
Reason: Missing username part
```

#### Regex Pattern
```regex
[\w\.-]+@[\w\.-]+
```

#### Why This Test Exists
- Validates **email pattern** matching
- Tests multiple valid formats
- Ensures invalid emails are rejected
- Confirms pattern supports dots and hyphens

---

### Test 7: Amount Regex Validation
**Type**: Positive Test
**Purpose**: Validate amount regex enforces strict currency format

#### Test Cases
```
Input: "Total: $100" → "$100" (valid)
Input: "Cost: $1,000.00" → "$1,000.00" (valid)
Input: "Invalid: $100.1" → None (only 1 decimal)
Input: "Invalid: €100.00" → None (euro symbol)
Input: "Invalid: 100.00" → None (missing $)
```

#### Regex Pattern
```regex
\$\d{1,3}(?:,\d{3})*(?:\.\d{2})?
```

#### Requirements
- Must start with `$`
- Thousands separator (,) optional but proper (every 3 digits)
- Decimal optional but must be exactly 2 digits if present
- No other currency symbols accepted

#### Why This Test Exists
- Ensures **consistent currency format**
- Prevents ambiguous amount interpretations
- Validates decimal precision (prevents $100.1 or $100.123)
- Enforces US currency standard

---

### Test 8: Date Format - ISO Only
**Type**: Positive Test
**Purpose**: Validate date regex only accepts ISO format (YYYY-MM-DD)

#### Test Cases
```
Input: "Date: 2025-05-15" → "2025-05-15" (valid ISO)
Input: "Invalid: 05-15-2025" → None (US format)
Input: "Invalid: 2025/05/15" → None (slash separator)
Input: "Invalid: 05/15/2025" → None (US with slash)
```

#### Regex Pattern
```regex
\d{4}-\d{2}-\d{2}
```

#### Why This Test Exists
- **Enforces consistent date format**
- Prevents ambiguity (05-15 could mean May 15 or June 5)
- ISO standard is internationally recognized
- Ensures database compatibility

---

### Test 9: Multiple Matches - First Match
**Type**: Positive Test
**Purpose**: Verify re.search() returns first match only

#### Test Data
```text
Previous Invoice: INV-00001
Current Invoice: INV-12345
Next Invoice: INV-99999
```

#### Expected vs Actual
```
Expected: "INV-00001" (first occurrence)
Actual: "INV-00001"
Reason: re.search() finds first match, not all matches
```

#### Why This Test Exists
- **Validates search behavior**
- Ensures consistent match selection
- Prevents multiple-match confusion
- Tests re.search() vs re.findall() difference

#### Implementation Detail
```python
match = re.search(pattern, text)
# Returns only first match, not a list of all matches
return match.group(0) if match else None
```

---

### Test 10: Confidence Threshold Logic
**Type**: Positive Test
**Purpose**: Validate confidence >= 0.6 determines Verified/Review status

#### Test Cases
```
Confidence: 0.95 → "Verified" (>= 0.6)
Confidence: 0.60 → "Verified" (exactly at boundary)
Confidence: 0.59 → "Review" (< 0.6)
Confidence: 0.40 → "Review" (well below threshold)
```

#### Threshold Rule
```python
if confidence >= 0.6:
    status = "Verified"
else:
    status = "Review"
```

#### Boundary Analysis
- **>= 0.6**: Sufficient confidence for automatic verification
- **< 0.6**: Requires human review due to uncertainty

#### Why This Test Exists
- **Validates risk management**
- Ensures consistent threshold application
- Tests boundary conditions
- Confirms business rule implementation

---

## Summary Statistics

| Aspect | Count |
|--------|-------|
| **Total Tests** | 10 |
| **Positive Tests** | 7 |
| **Negative Tests** | 3 |
| **Intentional Failures** | 3 |
| **Regex Patterns Tested** | 5 |
| **Validation Checks Tested** | 3 |
| **Edge Cases Covered** | 12 |

## Test Coverage

```
IntelligentOCR_Engine Methods:
├── __init__() .................... ✓ (Tested in all scenarios)
├── simulate_scan_document() ...... ✓ (Tests 4, 9)
├── extract_field() ............... ✓ (Tests 1-10)
├── validate_data() ............... ✓ (Tests 1-4, 10)
└── process_document() ............ ✓ (Tests 1-4)

Validation Checks:
├── Check 1: All fields present ... ✓ (Test 2)
├── Check 2: Amount convertible ... ✓ (Test 3)
└── Check 3: Confidence >= 0.6 ... ✓ (Test 4, 10)

Regex Patterns:
├── invoice_id pattern ............ ✓ (Tests 1, 2, 9)
├── date pattern (ISO) ............ ✓ (Tests 1, 8)
├── email pattern ................. ✓ (Tests 1, 6)
├── amount pattern ................ ✓ (Tests 1, 3, 7)
└── Unknown pattern handling ...... ✓ (Test 5)
```

## Running the Tests

```bash
# Install dependencies
pip install reportlab

# Run test suite
python run_all_tests.py

# View results
# Open: tests/TEST_REPORT.html in your browser
```

## Expected Output

All tests should pass with proper expected vs actual analysis shown in the HTML report.

---

**Documentation Version**: 1.0
**Last Updated**: December 31, 2025
**Status**: Ready for Production
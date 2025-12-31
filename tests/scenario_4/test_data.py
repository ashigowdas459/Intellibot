# Scenario 4: Low OCR Confidence (Blurry Document)

test_invoice_text = """
INVOICE DOCUMENT
================

Vendor:  TechSolutions Inc.
Ref No:  INV-55555
Date:    2025-08-05
Contact: support@techsolutions.com

Description: Network Upgrade
Total Due: $7500.00

Thank you for your business.
"""

expected_output = {
    'invoice_id': 'INV-55555',
    'date': '2025-08-05',
    'vendor_email': 'support@techsolutions.com',
    'amount': '$7500.00',
    'amount_float': 7500.0,
    'status': 'Review'  # Note: status should be "Review" not "Verified"
}

test_description = """
This test validates low OCR confidence handling (10% probability).

Expected Behavior:
- All fields should extract successfully
- confidence_threshold will be set to 0.4 (< 0.6)
- validate_data() Check 3 will detect low confidence
- status should be set to: "Review"
- Should print: ⚠️ Validation Warning: Low OCR Confidence. Manual Review required.
"""
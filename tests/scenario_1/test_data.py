# Scenario 1: Valid Invoice - All Fields Present

test_invoice_text = """
INVOICE DOCUMENT
================

Vendor:  TechSolutions Inc.
Ref No:  INV-12345
Date:    2025-05-15
Contact: support@techsolutions.com

Description: Cloud Server Maintenance
Total Due: $5000.00

Thank you for your business.
"""

expected_output = {
    'invoice_id': 'INV-12345',
    'date': '2025-05-15',
    'vendor_email': 'support@techsolutions.com',
    'amount': '$5000.00',
    'amount_float': 5000.0,
    'status': 'Verified'
}

test_description = """
This test validates that the OCR engine correctly extracts and validates
a complete invoice with all required fields present.

Expected Behavior:
- invoice_id should be found: INV-12345
- date should be ISO format: 2025-05-15
- email should be extracted: support@techsolutions.com
- amount should be valid: $5000.00
- amount_float should parse correctly: 5000.0
- status should be: Verified (high confidence)
"""
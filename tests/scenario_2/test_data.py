# Scenario 2: Missing Invoice ID

test_invoice_text = """
INVOICE DOCUMENT
================

Vendor:  TechSolutions Inc.
Ref No:  [MISSING]
Date:    2025-06-20
Contact: billing@techsolutions.com

Description: Database Optimization
Total Due: $3500.00

Thank you for your business.
"""

expected_output = None

test_description = """
This test validates that the engine fails gracefully when invoice_id is missing.

Expected Behavior:
- invoice_id extraction should return None
- validate_data() Check 1 should fail
- process_document() should return None
- Should print: ❌ Validation Failed: Missing Invoice ID.
"""
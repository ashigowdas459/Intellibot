# Scenario 3: Invalid Amount Format

test_invoice_text = """
INVOICE DOCUMENT
================

Vendor:  TechSolutions Inc.
Ref No:  INV-98765
Date:    2025-07-10
Contact: support@techsolutions.com

Description: Security Audit
Total Due: FIVE THOUSAND DOLLARS

Thank you for your business.
"""

expected_output = None

test_description = """
This test validates that the engine fails when amount cannot be converted to float.

Expected Behavior:
- amount extraction will fail (no $ sign)
- validate_data() Check 2 will attempt float conversion
- ValueError will be caught
- process_document() should return None
- Should print: ❌ Validation Failed: Invalid Amount format.
"""
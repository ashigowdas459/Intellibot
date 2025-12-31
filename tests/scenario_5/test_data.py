# Scenario 5: Unknown Field Extraction

test_cases = [
    {
        'field_name': 'phone_number',
        'text': 'Phone: 555-1234',
        'expected': None
    },
    {
        'field_name': 'address',
        'text': '123 Main St, City, State 12345',
        'expected': None
    },
    {
        'field_name': 'invoice_id',  # Valid field
        'text': 'Invoice: INV-11111',
        'expected': 'INV-11111'
    }
]

test_description = """
This test validates field extraction with undefined patterns.

Expected Behavior:
- extract_field("phone_number", text) should return None (pattern not defined)
- extract_field("address", text) should return None (pattern not defined)
- extract_field("invoice_id", text) should find match (pattern defined)
- Should handle gracefully without errors
"""
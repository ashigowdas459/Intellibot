# Scenario 7: Amount Regex Validation

test_cases = [
    {
        'text': 'Total: $100',
        'expected': '$100',
        'valid': True
    },
    {
        'text': 'Cost: $1,000.00',
        'expected': '$1,000.00',
        'valid': True
    },
    {
        'text': 'Due: $10,000',
        'expected': '$10,000',
        'valid': True
    },
    {
        'text': 'Amount: $500.50',
        'expected': '$500.50',
        'valid': True
    },
    {
        'text': 'Invalid: $100.1',
        'expected': None,
        'valid': False
    },
    {
        'text': 'Invalid: €100.00',
        'expected': None,
        'valid': False
    },
    {
        'text': 'Invalid: 100.00',
        'expected': None,
        'valid': False
    }
]

test_description = """
This test validates amount regex pattern: \$\d{1,3}(?:,\d{3})*(?:\.\d{2})?

Expected Behavior:
- Must start with $
- Supports thousands separator (,)
- Supports cents (.XX)
- Rejects non-$ currencies
- Rejects incomplete decimals
"""
# Scenario 8: Date Format Validation (ISO Only)

test_cases = [
    {
        'text': 'Date: 2025-05-15',
        'expected': '2025-05-15',
        'valid': True
    },
    {
        'text': 'Issued: 2020-12-01',
        'expected': '2020-12-01',
        'valid': True
    },
    {
        'text': 'Created: 2023-01-31',
        'expected': '2023-01-31',
        'valid': True
    },
    {
        'text': 'Invalid: 05-15-2025',
        'expected': None,
        'valid': False
    },
    {
        'text': 'Invalid: 2025/05/15',
        'expected': None,
        'valid': False
    },
    {
        'text': 'Invalid: 05/15/2025',
        'expected': None,
        'valid': False
    }
]

test_description = """
This test validates date regex pattern: \d{4}-\d{2}-\d{2}

Expected Behavior:
- Must be ISO format: YYYY-MM-DD
- Rejects US format: MM-DD-YYYY
- Rejects slash separators: /
- Only accepts hyphen: -
"""
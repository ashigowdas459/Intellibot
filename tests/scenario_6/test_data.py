# Scenario 6: Email Pattern Validation

test_cases = [
    {
        'text': 'Contact: support@techsolutions.com',
        'expected': 'support@techsolutions.com',
        'valid': True
    },
    {
        'text': 'Email: user.name@domain.co.uk',
        'expected': 'user.name@domain.co.uk',
        'valid': True
    },
    {
        'text': 'Email: john-doe@company.org',
        'expected': 'john-doe@company.org',
        'valid': True
    },
    {
        'text': 'Invalid: test@',
        'expected': None,
        'valid': False
    },
    {
        'text': 'Invalid: @example.com',
        'expected': None,
        'valid': False
    },
    {
        'text': 'Invalid: test@.com',
        'expected': None,
        'valid': False
    }
]

test_description = """
This test validates email regex pattern: [\w\.-]+@[\w\.-]+

Expected Behavior:
- Valid emails should be extracted
- Invalid emails should return None
- Pattern should support dots and hyphens
- Pattern should reject incomplete addresses
"""
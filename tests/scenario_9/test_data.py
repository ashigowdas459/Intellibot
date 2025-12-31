# Scenario 9: Multiple Matches - Returns First

test_cases = [
    {
        'text': """
        Previous Invoice: INV-00001
        Current Invoice: INV-12345
        Next Invoice: INV-99999
        """,
        'expected': 'INV-00001',
        'description': 'Should return first match'
    },
    {
        'text': """
        Email 1: old@example.com
        Email 2: new@example.com
        """,
        'expected': 'old@example.com',
        'description': 'First email should be extracted'
    }
]

test_description = """
This test validates that re.search() returns the first match, not all matches.

Expected Behavior:
- When multiple patterns match in text
- Only the first match is returned
- re.search() is used (not re.findall())
"""
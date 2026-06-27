"""
SQL Validator module.
Validates generated SQL to prevent destructive or dangerous queries.
Only SELECT statements are allowed.
"""

import sqlparse
import re


# Keywords that are absolutely forbidden
FORBIDDEN_KEYWORDS = [
    'DROP', 'DELETE', 'TRUNCATE', 'UPDATE', 'ALTER',
    'INSERT', 'CREATE', 'REPLACE', 'RENAME', 'GRANT',
    'REVOKE', 'LOCK', 'UNLOCK', 'LOAD', 'CALL',
    'EXEC', 'EXECUTE', 'MERGE', 'UPSERT',
]

# Only SELECT is allowed as the primary statement type
ALLOWED_STATEMENT_TYPES = ['SELECT', 'UNKNOWN']


def clean_sql(sql: str) -> str:
    """
    Strips markdown code blocks and extra whitespace from the LLM output.
    """
    # Remove markdown code fences like ```sql ... ``` or ``` ... ```
    sql = re.sub(r'```(?:sql)?', '', sql, flags=re.IGNORECASE)
    sql = sql.strip().strip('`').strip()
    return sql


def validate_sql(sql: str) -> dict:
    """
    Validates the SQL query for safety.

    Returns:
        dict with keys:
            - is_valid (bool)
            - error (str | None)
            - cleaned_sql (str)
    """
    cleaned = clean_sql(sql)

    if not cleaned:
        return {
            'is_valid': False,
            'error': 'Empty SQL query received from AI.',
            'cleaned_sql': cleaned,
        }

    # Parse the SQL
    try:
        parsed_statements = sqlparse.parse(cleaned)
    except Exception as e:
        return {
            'is_valid': False,
            'error': f'SQL parsing failed: {str(e)}',
            'cleaned_sql': cleaned,
        }

    if not parsed_statements:
        return {
            'is_valid': False,
            'error': 'Could not parse the SQL query.',
            'cleaned_sql': cleaned,
        }

    # Check each statement
    for stmt in parsed_statements:
        stmt_type = stmt.get_type()

        # Must be SELECT
        if stmt_type and stmt_type.upper() not in ALLOWED_STATEMENT_TYPES:
            return {
                'is_valid': False,
                'error': f'Only SELECT queries are allowed. Detected: {stmt_type}',
                'cleaned_sql': cleaned,
            }

        # Keyword-level check (case-insensitive)
        sql_upper = cleaned.upper()
        for keyword in FORBIDDEN_KEYWORDS:
            # Use word boundary to avoid false positives (e.g., 'CREATED_AT' containing 'CREATE')
            pattern = r'\b' + keyword + r'\b'
            if re.search(pattern, sql_upper):
                return {
                    'is_valid': False,
                    'error': f'Forbidden keyword detected: {keyword}. Only SELECT queries are permitted.',
                    'cleaned_sql': cleaned,
                }

    # Must start with SELECT (after cleaning)
    first_word = cleaned.strip().split()[0].upper() if cleaned.strip() else ''
    if first_word != 'SELECT':
        return {
            'is_valid': False,
            'error': f'Query must begin with SELECT. Found: "{first_word}"',
            'cleaned_sql': cleaned,
        }

    return {
        'is_valid': True,
        'error': None,
        'cleaned_sql': cleaned,
    }

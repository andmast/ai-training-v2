"""Security utilities for input validation and sanitization."""

import re
import logging
from typing import List, Optional

logger = logging.getLogger(__name__)


def sanitize_input(input_string: str) -> str:
    """Sanitize user input to prevent injection attacks."""
    if not isinstance(input_string, str):
        return str(input_string)
    
    # Remove dangerous SQL patterns
    dangerous_patterns = [
        r"<script.*?>.*?</script>",  # Remove script tags completely
        r"'", r'"', r";", r"--", r"/\*", r"\*/",
        r"\bxp_", r"\bsp_", r"\bDROP\b", r"\bDELETE\b",
        r"\bUPDATE\b", r"\bINSERT\b", r"\bEXEC\b"
    ]
    
    sanitized = input_string
    for pattern in dangerous_patterns:
        sanitized = re.sub(pattern, "", sanitized, flags=re.IGNORECASE)
    
    # Remove excessive whitespace
    sanitized = re.sub(r'\s+', ' ', sanitized).strip()
    
    return sanitized


def validate_sql(sql: str) -> tuple[bool, Optional[str]]:
    """Validate SQL query for safety."""
    if not sql or not isinstance(sql, str):
        return False, "Invalid SQL query"
    
    # Convert to uppercase for checking
    sql_upper = sql.upper().strip()
    
    # Allow only SELECT statements for analytics
    if not sql_upper.startswith('SELECT'):
        return False, "Only SELECT queries are allowed"
    
    # Check for dangerous operations
    dangerous_keywords = [
        'DROP', 'DELETE', 'UPDATE', 'INSERT', 'ALTER', 'CREATE',
        'TRUNCATE', 'EXEC', 'EXECUTE', 'DECLARE', 'xp_', 'sp_'
    ]
    
    for keyword in dangerous_keywords:
        if keyword in sql_upper:
            return False, f"Dangerous keyword detected: {keyword}"
    
    # Check for comment injections
    if '--' in sql or '/*' in sql:
        return False, "Comments not allowed in queries"
    
    return True, None


def escape_sql_string(value: str) -> str:
    """Escape string values for SQL queries."""
    if not isinstance(value, str):
        return str(value)
    
    # Escape single quotes
    escaped = value.replace("'", "''")
    return f"'{escaped}'"


def validate_query_params(params: dict) -> tuple[bool, Optional[str]]:
    """Validate query parameters."""
    if not isinstance(params, dict):
        return False, "Parameters must be a dictionary"
    
    # Check for reasonable parameter limits
    if len(params) > 50:
        return False, "Too many parameters"
    
    for key, value in params.items():
        if not isinstance(key, str):
            return False, "Parameter keys must be strings"
        
        if len(key) > 100:
            return False, "Parameter key too long"
        
        if isinstance(value, str) and len(value) > 1000:
            return False, "Parameter value too long"
    
    return True, None

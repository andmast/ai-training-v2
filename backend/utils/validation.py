"""Additional validation utilities."""

from .security import sanitize_input, validate_sql

def sanitize_query(query: str) -> str:
    """Sanitize query input."""
    return sanitize_input(query)

__all__ = ["sanitize_query"]

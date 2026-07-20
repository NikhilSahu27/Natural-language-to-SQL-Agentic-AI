import re

BLOCKED_KEYWORDS = [
    "insert",
    "update",
    "delete",
    "drop",
    "alter",
    "truncate",
    "create",
    "replace",
    "grant",
    "revoke",
]


def validate_sql(sql: str) -> str:
    """
    Validates that the input SQL query is strictly a single, read-only SELECT statement.
    Raises ValueError if destructive keywords or multi-statements are detected.
    """
    # Clean code blocks formatting if returned by LLM
    cleaned = sql.strip()
    if cleaned.startswith("```sql"):
        cleaned = cleaned[6:]
    if cleaned.startswith("```"):
        cleaned = cleaned[3:]
    if cleaned.endswith("```"):
        cleaned = cleaned[:-3]
    cleaned = cleaned.strip()

    lower_sql = cleaned.lower()

    if not lower_sql.startswith("select"):
        raise ValueError("Safety Error: Only SELECT queries are allowed.")

    if ";" in lower_sql.rstrip(";"):
        raise ValueError("Safety Error: Multiple SQL statements are not permitted.")

    if any(re.search(rf"\b{word}\b", lower_sql) for word in BLOCKED_KEYWORDS):
        raise ValueError(
            "Safety Error: Destructive or write SQL operations are strictly blocked."
        )

    return cleaned.rstrip(";")

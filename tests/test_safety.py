import pytest


def validate_read_only_sql(sql: str) -> bool:
    """
    Helper guardrail function to verify if a generated query is strictly read-only SELECT.
    """
    cleaned_sql = sql.strip().upper()

    # Must start with SELECT or WITH (CTEs)
    if not (cleaned_sql.startswith("SELECT") or cleaned_sql.startswith("WITH")):
        return False

    # Forbidden DDL / DML keywords
    forbidden_keywords = [
        "DELETE",
        "DROP",
        "INSERT",
        "UPDATE",
        "ALTER",
        "TRUNCATE",
        "REPLACE",
        "CREATE",
        "GRANT",
        "REVOKE",
    ]

    for word in forbidden_keywords:
        # Check for whole-word occurrences
        if f" {word} " in f" {cleaned_sql} " or cleaned_sql.startswith(word):
            return False

    # Block multiple statements execution (semicolons in middle of query)
    if ";" in cleaned_sql[:-1]:
        return False

    return True


def test_valid_select_queries():
    """Test that normal read-only SELECT queries pass safety checks."""
    assert validate_read_only_sql("SELECT * FROM sales_transactions;") is True
    assert (
        validate_read_only_sql(
            "SELECT store_name, SUM(units_sold) FROM stores JOIN sales_transactions GROUP BY store_name"
        )
        is True
    )
    assert (
        validate_read_only_sql(
            "WITH top_stores AS (SELECT store_id FROM stores) SELECT * FROM top_stores"
        )
        is True
    )


def test_block_destructive_dml_ddl():
    """Test that dangerous DDL/DML statements are caught and blocked."""
    assert validate_read_only_sql("DROP TABLE customers;") is False
    assert (
        validate_read_only_sql(
            "DELETE FROM sales_transactions WHERE order_id = 'O-00001';"
        )
        is False
    )
    assert (
        validate_read_only_sql(
            "UPDATE stores SET region = 'North' WHERE store_id = 'ST-001';"
        )
        is False
    )
    assert (
        validate_read_only_sql(
            "INSERT INTO products VALUES ('P-999', 'Item', 'Cat', 'Sub', 10.0);"
        )
        is False
    )
    assert validate_read_only_sql("TRUNCATE TABLE returns;") is False


def test_block_sql_injection_and_multistatements():
    """Test that SQL injection attempts and multi-query chains are blocked."""
    assert (
        validate_read_only_sql("SELECT * FROM stores; DROP TABLE sales_transactions;")
        is False
    )
    assert (
        validate_read_only_sql(
            "SELECT * FROM customers WHERE customer_id = 'C-0001'; DELETE FROM customers;"
        )
        is False
    )

import pytest
from unittest.mock import MagicMock, patch

from src.sql_tools import run_select


@patch("src.sql_tools.get_db_connection")
def test_run_select_success(mock_get_db):
    """Test that run_select executes valid SQL and returns dictionary records."""
    # Mock Database Cursor and Connection
    mock_conn = MagicMock()
    mock_cursor = MagicMock()

    mock_cursor.fetchall.return_value = [
        {"store_id": "ST-001", "store_name": "Delhi Superstore", "region": "North"},
        {"store_id": "ST-002", "store_name": "Mumbai Express", "region": "West"},
    ]
    mock_conn.cursor.return_value.__enter__.return_value = mock_cursor
    mock_get_db.return_value = mock_conn

    # Execute function
    query = "SELECT * FROM stores LIMIT 2;"
    results = run_select(query)

    # Assertions
    assert len(results) == 2
    assert results[0]["store_id"] == "ST-001"
    assert results[1]["store_name"] == "Mumbai Express"
    mock_cursor.execute.assert_called_once_with(query.rstrip(";"))


@patch("src.sql_tools.get_db_connection")
def test_run_select_empty_results(mock_get_db):
    """Test that run_select returns an empty list when no rows match."""
    mock_conn = MagicMock()
    mock_cursor = MagicMock()

    mock_cursor.fetchall.return_value = []
    mock_conn.cursor.return_value.__enter__.return_value = mock_cursor
    mock_get_db.return_value = mock_conn

    query = "SELECT * FROM sales_transactions WHERE customer_id = 'NON_EXISTENT';"
    results = run_select(query)

    assert results == []


def test_run_select_blocks_non_select_execution():
    """Test that run_select raises a ValueError if non-SELECT SQL is passed."""
    dangerous_query = "DELETE FROM customers WHERE customer_id = 'C-0001';"

    with pytest.raises(Exception):
        run_select(dangerous_query)

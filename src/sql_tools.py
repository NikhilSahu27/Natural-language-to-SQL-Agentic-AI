import mysql.connector
from src.config import (
    MYSQL_HOST,
    MYSQL_PORT,
    MYSQL_DATABASE,
    MYSQL_USER,
    MYSQL_PASSWORD,
)
from src.safety import validate_sql


def get_db_connection():
    return mysql.connector.connect(
        host=MYSQL_HOST,
        port=MYSQL_PORT,
        database=MYSQL_DATABASE,
        user=MYSQL_USER,
        password=MYSQL_PASSWORD,
    )


def run_select(sql: str) -> list:
    """
    Validates and executes a read-only SELECT query, returning results as a list of dictionaries.
    """
    safe_sql = validate_sql(sql)

    conn = get_db_connection()
    try:
        with conn.cursor(dictionary=True) as cursor:
            cursor.execute(safe_sql)
            rows = cursor.fetchall()
            return rows
    finally:
        conn.close()

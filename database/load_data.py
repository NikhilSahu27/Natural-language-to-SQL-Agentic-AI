import os
from pathlib import Path
import pandas as pd
import mysql.connector
from dotenv import load_dotenv

# Define root paths and load .env file
ROOT_DIR = Path(__file__).resolve().parents[1]
load_dotenv(ROOT_DIR / ".env", override=True)

# Database configuration
MYSQL_HOST = os.getenv("MYSQL_HOST", "localhost")
MYSQL_PORT = int(os.getenv("MYSQL_PORT", 3306))
MYSQL_DATABASE = os.getenv("MYSQL_DATABASE", "retail_agent_assignment")
MYSQL_USER = os.getenv("MYSQL_USER", "root")
MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD", "")

# print(
#     f"Connecting to MySQL Database at {MYSQL_HOST}:{MYSQL_PORT}, Database: {MYSQL_DATABASE}, User: {MYSQL_USER}, Password: {MYSQL_PASSWORD}"
# )

DATA_DIR = ROOT_DIR / "data"


def get_connection():
    return mysql.connector.connect(
        host=MYSQL_HOST,
        port=MYSQL_PORT,
        database=MYSQL_DATABASE,
        user=MYSQL_USER,
        password=MYSQL_PASSWORD,
    )


def load_stores(cursor):
    df = pd.read_csv(DATA_DIR / "stores.csv")
    query = """
        INSERT INTO stores (store_id, store_name, region, city, store_type)
        VALUES (%s, %s, %s, %s, %s)
        ON DUPLICATE KEY UPDATE
            store_name=VALUES(store_name),
            region=VALUES(region),
            city=VALUES(city),
            store_type=VALUES(store_type);
    """
    data = (
        df[["store_id", "store_name", "region", "city", "store_type"]]
        .where(pd.notnull(df), None)
        .values.tolist()
    )
    cursor.executemany(query, data)
    print(f"Loaded {len(data)} records into 'stores'")


def load_products(cursor):
    df = pd.read_csv(DATA_DIR / "products.csv")
    query = """
        INSERT INTO products (product_id, product_name, category, sub_category, base_price)
        VALUES (%s, %s, %s, %s, %s)
        ON DUPLICATE KEY UPDATE
            product_name=VALUES(product_name),
            category=VALUES(category),
            sub_category=VALUES(sub_category),
            base_price=VALUES(base_price);
    """
    data = (
        df[["product_id", "product_name", "category", "sub_category", "base_price"]]
        .where(pd.notnull(df), None)
        .values.tolist()
    )
    cursor.executemany(query, data)
    print(f"Loaded {len(data)} records into 'products'")


def load_customers(cursor):
    df = pd.read_csv(DATA_DIR / "customers.csv")
    query = """
        INSERT INTO customers (customer_id, customer_segment, signup_date, preferred_channel, city)
        VALUES (%s, %s, %s, %s, %s)
        ON DUPLICATE KEY UPDATE
            customer_segment=VALUES(customer_segment),
            signup_date=VALUES(signup_date),
            preferred_channel=VALUES(preferred_channel),
            city=VALUES(city);
    """
    data = (
        df[
            [
                "customer_id",
                "customer_segment",
                "signup_date",
                "preferred_channel",
                "city",
            ]
        ]
        .where(pd.notnull(df), None)
        .values.tolist()
    )
    cursor.executemany(query, data)
    print(f"Loaded {len(data)} records into 'customers'")


def load_sales_transactions(cursor):
    df = pd.read_csv(DATA_DIR / "sales_transactions.csv")
    query = """
        INSERT INTO sales_transactions 
        (order_id, order_date, store_id, product_id, customer_id, sales_channel, units_sold, unit_price, discount_pct, payment_status, delivery_status)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        ON DUPLICATE KEY UPDATE
            order_date=VALUES(order_date),
            store_id=VALUES(store_id),
            product_id=VALUES(product_id),
            customer_id=VALUES(customer_id),
            sales_channel=VALUES(sales_channel),
            units_sold=VALUES(units_sold),
            unit_price=VALUES(unit_price),
            discount_pct=VALUES(discount_pct),
            payment_status=VALUES(payment_status),
            delivery_status=VALUES(delivery_status);
    """
    cols = [
        "order_id",
        "order_date",
        "store_id",
        "product_id",
        "customer_id",
        "sales_channel",
        "units_sold",
        "unit_price",
        "discount_pct",
        "payment_status",
        "delivery_status",
    ]
    data = df[cols].where(pd.notnull(df), None).values.tolist()
    cursor.executemany(query, data)
    print(f"Loaded {len(data)} records into 'sales_transactions'")


def load_returns(cursor):
    df = pd.read_csv(DATA_DIR / "returns.csv")
    query = """
        INSERT INTO returns (return_id, order_id, return_date, return_reason)
        VALUES (%s, %s, %s, %s)
        ON DUPLICATE KEY UPDATE
            order_id=VALUES(order_id),
            return_date=VALUES(return_date),
            return_reason=VALUES(return_reason);
    """
    data = (
        df[["return_id", "order_id", "return_date", "return_reason"]]
        .where(pd.notnull(df), None)
        .values.tolist()
    )
    cursor.executemany(query, data)
    print(f"Loaded {len(data)} records into 'returns'")


def main():
    print("Connecting to MySQL Database...")
    try:
        conn = get_connection()
        cursor = conn.cursor()

        # Disable foreign key checks during ingestion for clean loading
        cursor.execute("SET FOREIGN_KEY_CHECKS = 0;")

        print("Starting Data Loading...")
        load_stores(cursor)
        load_products(cursor)
        load_customers(cursor)
        load_sales_transactions(cursor)
        load_returns(cursor)

        cursor.execute("SET FOREIGN_KEY_CHECKS = 1;")
        conn.commit()

        print("\nSuccessfully populated all tables!")

    except Exception as e:
        print(f"\nError loading data: {e}")
    finally:
        if "cursor" in locals():
            cursor.close()
        if "conn" in locals() and conn.is_connected():
            conn.close()


if __name__ == "__main__":
    main()

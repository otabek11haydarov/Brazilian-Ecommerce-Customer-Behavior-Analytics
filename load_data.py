import os
import sys
import time
from pathlib import Path

# Ensure UTF-8 output on Windows
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

from db_connect import get_connection, DB_CONFIG

BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"

TABLE_FILES = [
    ("customers",                          "olist_customers_dataset.csv"),
    ("geolocation",                        "olist_geolocation_dataset.csv"),
    ("sellers",                            "olist_sellers_dataset.csv"),
    ("product_category_name_translation",  "product_category_name_translation.csv"),
    ("products",                           "olist_products_dataset.csv"),
    ("orders",                             "olist_orders_dataset.csv"),
    ("order_items",                        "olist_order_items_dataset.csv"),
    ("order_payments",                     "olist_order_payments_dataset.csv"),
    ("order_reviews",                      "olist_order_reviews_dataset.csv"),
]

def execute_schema(conn):
    sql_path = BASE_DIR / "create_tables.sql"
    print("🔨 Creating tables and views from create_tables.sql...")
    with open(sql_path, "r", encoding="utf-8") as f:
        schema_sql = f.read()
    with conn.cursor() as cur:
        cur.execute(schema_sql)
    conn.commit()
    print("✅ Schema created successfully.\n")

def load_tables(conn):
    print("🚀 Loading CSV files into PostgreSQL tables...")
    total_start = time.time()
    
    with conn.cursor() as cur:
        for table_name, csv_filename in TABLE_FILES:
            csv_path = DATA_DIR / csv_filename
            if not csv_path.exists():
                print(f"⚠️ File not found: {csv_path}")
                continue
            
            t0 = time.time()
            copy_sql = f"COPY {table_name} FROM STDIN WITH (FORMAT csv, HEADER true);"
            with open(csv_path, "r", encoding="utf-8") as f:
                cur.copy_expert(copy_sql, f)
            
            # Fetch row count
            cur.execute(f"SELECT COUNT(*) FROM {table_name};")
            row_count = cur.fetchone()[0]
            elapsed = time.time() - t0
            print(f"  • {table_name:<36} → {row_count:>9,} rows loaded ({elapsed:.2f}s)")
            
    conn.commit()
    total_elapsed = time.time() - total_start
    print(f"\n🎉 All tables loaded successfully in {total_elapsed:.2f}s!\n")

def print_summary(conn):
    print("📊 Database Summary:")
    print("=" * 55)
    with conn.cursor() as cur:
        for table_name, _ in TABLE_FILES:
            cur.execute(f"SELECT COUNT(*) FROM {table_name};")
            count = cur.fetchone()[0]
            print(f"  {table_name:<38}: {count:>9,} rows")
    print("=" * 55)

if __name__ == "__main__":
    print(f"🔌 Connecting to PostgreSQL database: '{DB_CONFIG['dbname']}'...")
    conn = get_connection()
    if not conn:
        sys.exit(1)
    
    try:
        execute_schema(conn)
        load_tables(conn)
        print_summary(conn)
    finally:
        conn.close()
        print("🔒 Connection closed.")

import os
import sys
import psycopg2
from psycopg2 import OperationalError

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

DB_CONFIG = {
    "host":     os.getenv("DB_HOST", "localhost"),
    "port":     int(os.getenv("DB_PORT", 5432)),
    "dbname":   os.getenv("DB_NAME", "brazilian_ecommerce"),
    "user":     os.getenv("DB_USER", "postgres"),
    "password": os.getenv("DB_PASSWORD", ""),
}

def get_connection():
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        return conn
    except OperationalError as e:
        print(f"❌ Connection failed: {e}")
        return None

if __name__ == "__main__":
    conn = get_connection()
    if conn:
        print(f"✅ Connected to '{DB_CONFIG['dbname']}' on {DB_CONFIG['host']}:{DB_CONFIG['port']}")
        with conn.cursor() as cur:
            cur.execute("SELECT version();")
            print(f"🐘 PostgreSQL: {cur.fetchone()[0]}")
        conn.close()

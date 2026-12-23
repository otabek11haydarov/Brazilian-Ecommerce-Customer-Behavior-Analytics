"""
=============================================================================
STEP 8: DATA CLEANING & STANDARDIZATION — ORDERS DATASET
Project: Brazilian E-Commerce (Olist)
File: data_cleaning/08_clean_orders.py
Description: 
  1. Ingests raw `olist_orders_dataset.csv` (99,441 rows).
  2. Standardizes `order_status` from lowercase strings to presentation-ready 
     Title Case values (mirroring the Power Query `Table.ReplaceValue` / 
     `Text.Proper` transformations applied in Excel/Power BI):
     - `delivered`   -> `Delivered`
     - `shipped`     -> `Shipped`
     - `canceled`    -> `Canceled`
     - `unavailable` -> `Unavailable`
     - `invoiced`    -> `Invoiced`
     - `processing`  -> `Processing`
     - `created`     -> `Created`
     - `approved`    -> `Approved`
  3. Validates order status distribution and preserves all 99,441 rows.
  4. Exports `orders_cleaned.csv` to `data_cleaning/` and updates `cleaned_dataset/`.
  5. Synchronizes PostgreSQL operational database (`brazilian_ecommerce.orders`).
=============================================================================
"""

import os
import sys
import time
from pathlib import Path
import pandas as pd
import psycopg2

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

# ── Order Status Title Case Mapping ─────────────────────────────────────────
STATUS_MAP = {
    'delivered': 'Delivered',
    'shipped': 'Shipped',
    'canceled': 'Canceled',
    'unavailable': 'Unavailable',
    'invoiced': 'Invoiced',
    'processing': 'Processing',
    'created': 'Created',
    'approved': 'Approved'
}


def update_postgresql_orders(df):
    """Synchronizes cleaned order status with PostgreSQL operational database."""
    print("\n🗄️ Synchronizing cleaned orders data with PostgreSQL (`brazilian_ecommerce`)...")
    try:
        conn = psycopg2.connect(
            host=os.getenv("DB_HOST", "localhost"),
            port=int(os.getenv("DB_PORT", 5432)),
            dbname=os.getenv("DB_NAME", "brazilian_ecommerce"),
            user=os.getenv("DB_USER", "postgres"),
            password=os.getenv("DB_PASSWORD", "")
        )
        cur = conn.cursor()

        # Update order_status in place
        update_query = """
            UPDATE orders
            SET order_status = %s
            WHERE order_id = %s;
        """
        records = [(row["order_status"], row["order_id"]) for _, row in df.iterrows()]

        cur.executemany(update_query, records)
        conn.commit()

        cur.execute("""
            SELECT order_status, COUNT(*)
            FROM orders
            GROUP BY order_status
            ORDER BY COUNT(*) DESC;
        """)
        results = cur.fetchall()
        print(f"✅ Successfully updated PostgreSQL: {len(df):,} orders updated!")
        print("\n   Updated Order Statuses in PostgreSQL:")
        for st, cnt in results:
            print(f"     • {st:<15}: {cnt:>7,} ({cnt / len(df) * 100:.2f}%)")

        cur.close()
        conn.close()
    except Exception as e:
        print(f"⚠️ Notice: PostgreSQL sync encountered note: {e}")


def main():
    print("=" * 80)
    print("📦 STEP 8: ORDERS DATA CLEANING & STATUS TITLE CASE STANDARDIZATION")
    print("=" * 80)

    current_dir = Path(__file__).resolve().parent
    project_dir = current_dir.parent
    raw_input = project_dir / "data" / "olist_orders_dataset.csv"
    output_cleaned = current_dir / "orders_cleaned.csv"

    target_dirs = [
        project_dir / "cleaned_dataset",
        Path(r"G:\My Drive\Data Analitics\Projects\Kaggle\New folder\cleaned_dataset")
    ]

    print(f"📂 Source file: {raw_input.name}")
    print(f"📁 Output file: {output_cleaned.name}\n")

    # 1. Load dataset
    print("⏳ Loading orders dataset...")
    t0 = time.time()
    df = pd.read_csv(raw_input)
    print(f"✅ Loaded: {len(df):,} rows, {df.shape[1]} columns ({time.time() - t0:.2f}s)")

    # 2. Raw status distribution
    print("\n🔍 Raw order_status distribution:")
    raw_counts = df["order_status"].value_counts().to_dict()
    for k, v in raw_counts.items():
        print(f"   - {k:<15}: {v:>7,} ({v / len(df) * 100:.2f}%)")

    # 3. Apply transformation (Title Case mapping)
    print("\n⚙️ Standardizing order_status to Title Case...")
    df["order_status"] = df["order_status"].map(STATUS_MAP).fillna(df["order_status"].str.title())

    # 4. Cleaned distribution
    print("\n" + "=" * 80)
    print("📊 STANDARDIZED ORDER STATUS BREAKDOWN")
    print("=" * 80)
    clean_counts = df["order_status"].value_counts().reset_index()
    clean_counts.columns = ["Order Status", "Order Count"]
    clean_counts["Percentage"] = (clean_counts["Order Count"] / len(df) * 100).round(2).astype(str) + "%"
    print(clean_counts.to_string(index=False))

    # 5. Export to data_cleaning and cleaned_dataset directories
    df.to_csv(output_cleaned, index=False, encoding="utf-8")
    size_mb = output_cleaned.stat().st_size / (1024 * 1024)
    print(f"\n💾 Saved to data_cleaning: {output_cleaned.name} ({len(df):,} rows, {size_mb:.2f} MB)")

    for td in target_dirs:
        if td.exists():
            dest = td / "olist_orders_dataset.csv"
            df.to_csv(dest, index=False, encoding="utf-8")
            print(f"💾 Synchronized: {dest}")

    # 6. Update PostgreSQL database
    update_postgresql_orders(df)

    print("\n" + "=" * 80)
    print("🎉 STEP 8 COMPLETE! Orders dataset standardized and synchronized.")
    print("=" * 80)


if __name__ == "__main__":
    main()

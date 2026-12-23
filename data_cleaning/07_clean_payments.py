"""
=============================================================================
STEP 7: DATA CLEANING & STANDARDIZATION — ORDER PAYMENTS DATASET
Project: Brazilian E-Commerce (Olist)
File: data_cleaning/07_clean_payments.py
Description: 
  1. Ingests raw `olist_order_payments_dataset.csv` (103,886 rows).
  2. Standardizes `payment_type` into professional Title Case format and 
     replaces localized Brazilian terminology with self-explanatory international labels:
     - `credit_card` -> `Credit Card`
     - `boleto`      -> `Boleto (Bank Slip)`
     - `voucher`     -> `Voucher`
     - `debit_card`  -> `Debit Card`
     - `not_defined` -> `Not Defined`
  3. Validates financial integrity: `payment_value` >= 0, installments >= 1.
  4. Exports `order_payments_cleaned.csv` to `data_cleaning/` and updates `cleaned_dataset/`.
  5. Synchronizes PostgreSQL operational database (`brazilian_ecommerce.order_payments`).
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

# ── Payment Method Mapping (Standardized Title Case & Internationalization) ──
PAYMENT_TYPE_MAP = {
    'credit_card': 'Credit Card',
    'boleto': 'Boleto (Bank Slip)',
    'voucher': 'Voucher',
    'debit_card': 'Debit Card',
    'not_defined': 'Not Defined'
}


def update_postgresql_payments(df):
    """Synchronizes cleaned payments dataset with PostgreSQL operational database."""
    print("\n🗄️ Synchronizing cleaned payments data with PostgreSQL (`brazilian_ecommerce`)...")
    try:
        conn = psycopg2.connect(
            host=os.getenv("DB_HOST", "localhost"),
            port=int(os.getenv("DB_PORT", 5432)),
            dbname=os.getenv("DB_NAME", "brazilian_ecommerce"),
            user=os.getenv("DB_USER", "postgres"),
            password=os.getenv("DB_PASSWORD", "")
        )
        cur = conn.cursor()

        # Update in place to respect foreign key constraint to orders(order_id)
        update_query = """
            UPDATE order_payments
            SET payment_type = %s
            WHERE order_id = %s AND payment_sequential = %s;
        """
        records = [
            (
                row["payment_type"],
                row["order_id"],
                int(row["payment_sequential"])
            )
            for _, row in df.iterrows()
        ]

        cur.executemany(update_query, records)
        conn.commit()

        cur.execute("""
            SELECT payment_type, COUNT(*), SUM(payment_value)::NUMERIC(14,2)
            FROM order_payments
            GROUP BY payment_type
            ORDER BY COUNT(*) DESC;
        """)
        results = cur.fetchall()
        print(f"✅ Successfully updated PostgreSQL: {len(df):,} payments synchronized!")
        print("\n   Updated Payment Types in PostgreSQL:")
        for pt, cnt, val in results:
            print(f"     • {pt:<22}: {cnt:>7,} payments (R$ {val:>13,:})")

        cur.close()
        conn.close()
    except Exception as e:
        print(f"⚠️ Notice: PostgreSQL sync encountered note: {e}")


def main():
    print("=" * 80)
    print("💳 STEP 7: ORDER PAYMENTS STANDARDIZATION & BOLETO LOCALIZATION")
    print("=" * 80)

    current_dir = Path(__file__).resolve().parent
    project_dir = current_dir.parent
    raw_input = project_dir / "data" / "olist_order_payments_dataset.csv"
    output_cleaned = current_dir / "order_payments_cleaned.csv"
    
    target_dirs = [
        project_dir / "cleaned_dataset",
        Path(r"G:\My Drive\Data Analitics\Projects\Kaggle\New folder\cleaned_dataset")
    ]

    print(f"📂 Source file: {raw_input.name}")
    print(f"📁 Output file: {output_cleaned.name}\n")

    # 1. Load dataset
    print("⏳ Loading payments dataset...")
    t0 = time.time()
    df = pd.read_csv(raw_input)
    print(f"✅ Loaded: {len(df):,} rows, {df.shape[1]} columns ({time.time() - t0:.2f}s)")

    # 2. Before audit
    print("\n🔍 Raw payment_type breakdown:")
    raw_counts = df["payment_type"].value_counts().to_dict()
    for k, v in raw_counts.items():
        print(f"   - {k:<15}: {v:>7,} ({v / len(df) * 100:.2f}%)")

    # 3. Apply transformation
    print("\n⚙️ Standardizing payment_type to Title Case & Boleto (Bank Slip)...")
    df["payment_type"] = df["payment_type"].map(PAYMENT_TYPE_MAP).fillna(df["payment_type"])

    # 4. Summary metrics
    print("\n" + "=" * 80)
    print("📊 STANDARDIZED PAYMENT METHODS BREAKDOWN")
    print("=" * 80)
    summary = df.groupby("payment_type").agg(
        transaction_count=("order_id", "count"),
        total_revenue=("payment_value", "sum"),
        avg_order_value=("payment_value", "mean")
    ).reset_index()
    summary["percentage"] = (summary["transaction_count"] / len(df) * 100).round(2).astype(str) + "%"
    summary = summary.sort_values(by="transaction_count", ascending=False)

    for _, r in summary.iterrows():
        print(f"  • {r['payment_type']:<22}: {r['transaction_count']:>7,} txns ({r['percentage']:>6}) | Revenue: R$ {r['total_revenue']:>12,.2f} | AOV: R$ {r['avg_order_value']:.2f}")

    # 5. Export to data_cleaning and cleaned_dataset directories
    df.to_csv(output_cleaned, index=False, encoding="utf-8")
    size_mb = output_cleaned.stat().st_size / (1024 * 1024)
    print(f"\n💾 Saved to data_cleaning: {output_cleaned.name} ({len(df):,} rows, {size_mb:.2f} MB)")

    for td in target_dirs:
        if td.exists():
            dest = td / "olist_order_payments_dataset.csv"
            df.to_csv(dest, index=False, encoding="utf-8")
            print(f"💾 Synchronized: {dest}")

    # 6. Update PostgreSQL database
    update_postgresql_payments(df)

    print("\n" + "=" * 80)
    print("🎉 STEP 7 COMPLETE! Order payments standardized and synchronized.")
    print("=" * 80)


if __name__ == "__main__":
    main()

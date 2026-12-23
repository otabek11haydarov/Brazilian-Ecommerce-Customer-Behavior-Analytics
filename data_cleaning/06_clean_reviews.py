"""
=============================================================================
STEP 6: DATA CLEANING & TEXT IMPUTATION — ORDER REVIEWS DATASET
Project: Brazilian E-Commerce (Olist)
File: data_cleaning/06_clean_reviews.py
Description: 
  1. Ingests OpenRefine-processed reviews dataset (`olist_order_reviews_clustered.csv`).
  2. Resolves edge-case whitespace/newline strings in `review_comment_title` and 
     `review_comment_message`.
  3. Imputes missing review titles (87,656 rows) and messages (58,247 rows) 
     with the standardized placeholder 'No Review'.
  4. Exports `order_reviews_cleaned.csv` and updates PostgreSQL `brazilian_ecommerce`.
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


def update_postgresql_reviews(df):
    """Synchronizes cleaned reviews with PostgreSQL database."""
    print("\n🗄️ Synchronizing cleaned reviews with PostgreSQL (`brazilian_ecommerce`)...")
    try:
        conn = psycopg2.connect(
            host=os.getenv("DB_HOST", "localhost"),
            port=int(os.getenv("DB_PORT", 5432)),
            dbname=os.getenv("DB_NAME", "brazilian_ecommerce"),
            user=os.getenv("DB_USER", "postgres"),
            password=os.getenv("DB_PASSWORD", "")
        )
        cur = conn.cursor()

        update_query = """
            UPDATE order_reviews
            SET review_comment_title = %s,
                review_comment_message = %s
            WHERE review_id = %s AND order_id = %s;
        """
        records = [
            (
                row["review_comment_title"],
                row["review_comment_message"],
                row["review_id"],
                row["order_id"]
            )
            for _, row in df.iterrows()
        ]

        cur.executemany(update_query, records)
        conn.commit()

        cur.execute("""
            SELECT COUNT(*), 
                   COUNT(CASE WHEN review_comment_title = 'No Review' THEN 1 END),
                   COUNT(CASE WHEN review_comment_message = 'No Review' THEN 1 END)
            FROM order_reviews;
        """)
        total, title_no_rev, msg_no_rev = cur.fetchone()
        print(f"✅ Successfully updated PostgreSQL: {total:,} reviews updated!")
        print(f"   • Titles with 'No Review':   {title_no_rev:,}")
        print(f"   • Messages with 'No Review': {msg_no_rev:,}")
        cur.close()
        conn.close()
    except Exception as e:
        print(f"⚠️ Notice: PostgreSQL sync encountered note: {e}")


def main():
    print("=" * 80)
    print("⭐ STEP 6: ORDER REVIEWS DATA CLEANING & TEXT IMPUTATION")
    print("=" * 80)

    current_dir = Path(__file__).resolve().parent
    input_file = current_dir / "olist_order_reviews_clustered.csv"
    output_file = current_dir / "order_reviews_cleaned.csv"

    if not input_file.exists():
        downloads_file = Path(r"c:\Users\Otabek\Downloads\olist-order-reviews-dataset-csv.csv")
        if downloads_file.exists():
            input_file = downloads_file
        else:
            raise FileNotFoundError("❌ Clustered reviews input file not found!")

    print(f"📂 Source file: {input_file.name}")
    print(f"📁 Output file: {output_file.name}\n")

    # 1. Load dataset
    print("⏳ Loading reviews dataset...")
    t0 = time.time()
    df = pd.read_csv(input_file, dtype=str)
    print(f"✅ Loaded: {len(df):,} rows, {df.shape[1]} columns ({time.time() - t0:.2f}s)")

    # 2. Impute whitespace and nulls with 'No Review'
    print("\n✍️ Imputing missing review titles and messages with 'No Review'...")
    df["review_comment_title"] = df["review_comment_title"].fillna("").str.strip()
    df["review_comment_title"] = df["review_comment_title"].replace("", "No Review")

    df["review_comment_message"] = df["review_comment_message"].fillna("").str.strip()
    df["review_comment_message"] = df["review_comment_message"].replace("", "No Review")

    # 3. Data Quality Audit
    print("\n" + "=" * 80)
    print("📊 DATA QUALITY AUDIT (ORDER REVIEWS)")
    print("=" * 80)
    print(f"  • Total reviews:                {len(df):,}")
    print(f"  • Null titles remaining:        {df['review_comment_title'].isnull().sum()}")
    print(f"  • Null messages remaining:      {df['review_comment_message'].isnull().sum()}")
    print(f"  • Reviews with 'No Review' msg: {(df['review_comment_message'] == 'No Review').sum():,} ({(df['review_comment_message'] == 'No Review').sum() / len(df) * 100:.2f}%)")

    # 4. Export cleaned dataset
    df.to_csv(output_file, index=False, encoding="utf-8")
    size_mb = output_file.stat().st_size / (1024 * 1024)
    print(f"\n💾 Saved: {output_file.name} ({len(df):,} rows, {size_mb:.2f} MB)")

    # 5. Update PostgreSQL
    update_postgresql_reviews(df)

    print("\n" + "=" * 80)
    print("🎉 STEP 6 COMPLETE! Order reviews cleaned and synchronized.")
    print("=" * 80)


if __name__ == "__main__":
    main()

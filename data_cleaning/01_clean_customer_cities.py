"""
=============================================================================
STEP 1: DATA CLEANING — CUSTOMER CITIES STANDARDIZATION
Project: Brazilian E-Commerce (Olist)
File: data_cleaning/01_clean_customer_cities.py
Description: Cleans and standardizes customer city names (`customer_city`)
             by stripping diacritical accents (Unicode NFKD -> ASCII),
             trimming redundant whitespace, and converting strings to 
             international Title Case format.
=============================================================================
"""

import sys
import unicodedata
import time
from pathlib import Path
import pandas as pd

# Ensure UTF-8 output encoding on Windows console
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass


def clean_city_name(city):
    """
    Cleans and standardizes city names to international reporting standards:
    1. Safely handles and passes through NaN / None values.
    2. Strips diacritical accents using Unicode NFKD normalization (ASCII encoding).
       Examples: 'são paulo' -> 'sao paulo', 'olivença' -> 'olivenca'.
    3. Trims leading/trailing whitespaces and collapses consecutive internal spaces.
    4. Converts the normalized string into Title Case format (e.g., 'Sao Paulo').
    """
    if pd.isna(city) or not isinstance(city, str):
        return city
    
    # Strip accents via Unicode decomposition
    normalized = unicodedata.normalize("NFKD", city)
    ascii_city = normalized.encode("ASCII", "ignore").decode("utf-8")
    
    # Remove redundant whitespace and apply Title Case
    cleaned = " ".join(ascii_city.strip().split()).title()
    return cleaned


def main():
    print("=" * 80)
    print("🧹 STEP 1: CUSTOMER CITIES STANDARDIZATION (City Cleaning)")
    print("=" * 80)

    # 1. Resolve file paths dynamically
    current_dir = Path(__file__).resolve().parent
    project_root = current_dir.parent

    if (project_root / "data").exists():
        input_file = project_root / "data" / "olist_customers_dataset.csv"
    elif (current_dir / "data").exists():
        input_file = current_dir / "data" / "olist_customers_dataset.csv"
    else:
        input_file = Path(r"G:\My Drive\Data Analitics\Projects\Kaggle\brazilian-ecommerce\data\olist_customers_dataset.csv")

    output_file = current_dir / "customers_cleaned.csv"

    if not input_file.exists():
        raise FileNotFoundError(f"❌ Input file not found: {input_file}")

    print(f"📂 Input file (Raw dataset):    {input_file.name}")
    print(f"📁 Output file (Cleaned data):  {output_file.name}\n")

    # 2. Load dataset (preserving 5-digit zip codes as strings to keep leading zeros)
    print("⏳ Loading dataset...")
    t0 = time.time()
    df = pd.read_csv(input_file, dtype={"customer_zip_code_prefix": str})
    print(f"✅ Loaded: {len(df):,} rows, {df.shape[1]} columns ({time.time() - t0:.2f}s)")

    # 3. Clean customer city names
    print("⚙️ Cleaning city names (Accent removal + Whitespace trimming + Title Case)...")
    t1 = time.time()
    
    # Preserve original raw values for audit and verification
    df["customer_city_raw"] = df["customer_city"]
    
    # Apply cleaning transformation
    df["customer_city"] = df["customer_city_raw"].apply(clean_city_name)
    clean_time = time.time() - t1
    print(f"✅ Cleaning complete ({clean_time:.2f}s)!\n")

    # 4. Display comparison and summary statistics (Before vs After)
    print("=" * 80)
    print("🔍 COMPARISON & SUMMARY STATISTICS (BEFORE vs AFTER)")
    print("=" * 80)
    print(f"  • Total rows processed:          {len(df):,}")
    print(f"  • Raw unique cities count:       {df['customer_city_raw'].nunique():,}")
    print(f"  • Cleaned unique cities count:   {df['customer_city'].nunique():,}")
    print(f"  • Missing (Null) values count:   {df['customer_city'].isnull().sum()}")

    print("\n📋 Sample of first 10 rows:")
    print("-" * 80)
    sample_df = df[["customer_id", "customer_zip_code_prefix", "customer_city_raw", "customer_city", "customer_state"]].head(10)
    print(sample_df.to_string(index=False))
    print("-" * 80)

    # 5. Export cleaned dataset to CSV
    print(f"\n💾 Saving Step 1 output to: {output_file.name}...")
    final_cols = [
        "customer_id",
        "customer_unique_id",
        "customer_zip_code_prefix",
        "customer_city",
        "customer_city_raw",
        "customer_state"
    ]
    df[final_cols].to_csv(output_file, index=False, encoding="utf-8")
    file_size_mb = output_file.stat().st_size / (1024 * 1024)

    print(f"🎉 STEP 1 COMPLETE! File size: {file_size_mb:.2f} MB")
    print(f"📍 Location: {output_file}")
    print("=" * 80)


if __name__ == "__main__":
    main()

"""
=============================================================================
STEP 3: DATA CLEANING & GEOGRAPHIC VALIDATION — GEOLOCATION DATASET
Project: Brazilian E-Commerce (Olist)
File: data_cleaning/03_clean_geolocation.py
Description: 
  1. Loads OpenRefine-clustered geolocation dataset.
  2. Ensures 5-digit zero-padded string format for `geolocation_zip_code_prefix`.
  3. Cleans and standardizes city names (removes diacritical accents, 
     trims whitespace, converts to Title Case).
  4. Inspects and filters corrupt GPS coordinates lying outside Brazil's 
     geographic boundaries (e.g., points erroneously located in Europe/USA).
  5. Removes exact duplicate records (~280k duplicate rows).
  6. Produces two outputs:
     a) `geolocation_cleaned.csv` (Deduplicated, valid coordinate records).
     b) `geolocation_zip_lookup.csv` (Aggregated 1:1 ZIP-level lookup table 
        with centroid lat/lng for fast Power BI / GIS mapping).
=============================================================================
"""

import sys
import unicodedata
import time
from pathlib import Path
import pandas as pd
import numpy as np

# Ensure UTF-8 console output encoding on Windows
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass


def clean_city_name(city):
    """
    Normalizes city names to international reporting standards:
    1. Handles NaN/None values safely.
    2. Strips accents/diacritics using Unicode NFKD -> ASCII decomposition.
    3. Trims redundant whitespace.
    4. Converts strings to Title Case (e.g., 'Sao Paulo').
    """
    if pd.isna(city) or not isinstance(city, str):
        return city
    normalized = unicodedata.normalize("NFKD", city)
    ascii_city = normalized.encode("ASCII", "ignore").decode("utf-8")
    return " ".join(ascii_city.strip().split()).title()


def main():
    print("=" * 80)
    print("🗺 STEP 3: GEOLOCATION DATA CLEANING & COORDINATES VALIDATION")
    print("=" * 80)

    # 1. Resolve file paths
    current_dir = Path(__file__).resolve().parent
    local_input = current_dir / "olist_geolocation_clustered.csv"
    downloads_input = Path(r"C:\Users\Otabek\Downloads\olist-geolocation-dataset-csv.csv")

    if local_input.exists():
        input_file = local_input
    elif downloads_input.exists():
        input_file = downloads_input
    else:
        raise FileNotFoundError("❌ Geolocation input file not found!")

    output_cleaned = current_dir / "geolocation_cleaned.csv"
    output_lookup = current_dir / "geolocation_zip_lookup.csv"

    print(f"📂 Source file: {input_file.name}")
    print(f"📁 Output cleaned: {output_cleaned.name}")
    print(f"📁 Output lookup:  {output_lookup.name}\n")

    # 2. Load dataset
    print("⏳ Loading geolocation dataset...")
    t0 = time.time()
    df = pd.read_csv(input_file, dtype={"geolocation_zip_code_prefix": str})
    print(f"✅ Loaded: {len(df):,} rows, {df.shape[1]} columns ({time.time() - t0:.2f}s)")

    # 3. Format 5-digit ZIP codes (zero-padding)
    print("\n🔢 Standardizing 5-digit ZIP codes with zero-padding...")
    df["geolocation_zip_code_prefix"] = df["geolocation_zip_code_prefix"].str.strip().str.zfill(5)

    # 4. Clean city names
    print("⚙️ Cleaning city names (ASCII normalization, whitespace trim, Title Case)...")
    t1 = time.time()
    df["geolocation_city_raw"] = df["geolocation_city"]
    df["geolocation_city"] = df["geolocation_city_raw"].apply(clean_city_name)
    print(f"✅ City names standardized ({time.time() - t1:.2f}s)")
    print(f"   • Unique raw cities:     {df['geolocation_city_raw'].nunique():,}")
    print(f"   • Unique cleaned cities: {df['geolocation_city'].nunique():,}")

    # 5. Geographic Coordinates Inspection & Outlier Filtering
    print("\n🔍 Validating GPS Coordinates (Brazil Bounding Box)...")
    # Brazil coordinates boundary box:
    # Latitude:  -33.75° (Chuí, South) to +5.27° (Mount Caburaí, North)
    # Longitude: -73.98° (Serra do Divisor, West) to -32.00° (Fernando de Noronha, East)
    LAT_MIN, LAT_MAX = -33.75, 5.27
    LNG_MIN, LNG_MAX = -73.98, -32.00

    outliers_mask = (
        (df["geolocation_lat"] < LAT_MIN) | (df["geolocation_lat"] > LAT_MAX) |
        (df["geolocation_lng"] < LNG_MIN) | (df["geolocation_lng"] > LNG_MAX)
    )
    outliers_count = outliers_mask.sum()
    print(f"⚠️ Detected corrupt GPS readings outside Brazil: {outliers_count:,} rows")

    if outliers_count > 0:
        print("   Sample of corrupt GPS coordinate outliers (locations in Europe / North America / oceans):")
        sample_outliers = df[outliers_mask][
            ["geolocation_zip_code_prefix", "geolocation_lat", "geolocation_lng", "geolocation_city", "geolocation_state"]
        ].head(5)
        for _, row in sample_outliers.iterrows():
            print(f"   - ZIP {row['geolocation_zip_code_prefix']}: Lat={row['geolocation_lat']:.4f}, Lng={row['geolocation_lng']:.4f} ({row['geolocation_city']}, {row['geolocation_state']})")

    # Filter out coordinate anomalies
    df_valid = df[~outliers_mask].copy()
    print(f"✅ Retained valid Brazilian coordinates: {len(df_valid):,} rows")

    # 6. Deduplication
    print("\n🧹 Deduplicating exact duplicate rows...")
    duplicates_count = df_valid.duplicated(subset=["geolocation_zip_code_prefix", "geolocation_lat", "geolocation_lng", "geolocation_city", "geolocation_state"]).sum()
    print(f"   • Exact duplicate rows found: {duplicates_count:,}")

    df_cleaned = df_valid.drop_duplicates(
        subset=["geolocation_zip_code_prefix", "geolocation_lat", "geolocation_lng", "geolocation_city", "geolocation_state"]
    ).copy()
    print(f"✅ Clean deduplicated dataset: {len(df_cleaned):,} rows")

    # 7. Create Aggregated Canonical ZIP-Level Lookup Table (Centroid Coordinates)
    print("\n📊 Aggregating to Canonical ZIP-level Lookup (1 row per ZIP code)...")
    zip_lookup = df_cleaned.groupby("geolocation_zip_code_prefix").agg(
        geolocation_lat=("geolocation_lat", "mean"),
        geolocation_lng=("geolocation_lng", "mean"),
        geolocation_city=("geolocation_city", lambda x: x.mode().iloc[0] if not x.empty else ""),
        geolocation_state=("geolocation_state", lambda x: x.mode().iloc[0] if not x.empty else "")
    ).reset_index()

    # Round coordinates to 6 decimal places (~10cm precision)
    zip_lookup["geolocation_lat"] = zip_lookup["geolocation_lat"].round(6)
    zip_lookup["geolocation_lng"] = zip_lookup["geolocation_lng"].round(6)
    print(f"✅ Canonical ZIP lookup generated: {len(zip_lookup):,} unique postal codes")

    # 8. Export Files
    print("\n💾 Exporting cleaned files...")
    
    # Export 1: Cleaned deduplicated records
    clean_cols = [
        "geolocation_zip_code_prefix",
        "geolocation_lat",
        "geolocation_lng",
        "geolocation_city",
        "geolocation_state"
    ]
    df_cleaned[clean_cols].to_csv(output_cleaned, index=False, encoding="utf-8")
    size_cleaned = output_cleaned.stat().st_size / (1024 * 1024)
    print(f"  • {output_cleaned.name:<30} ({len(df_cleaned):>9,} rows, {size_cleaned:.2f} MB)")

    # Export 2: Canonical ZIP lookup table
    zip_lookup.to_csv(output_lookup, index=False, encoding="utf-8")
    size_lookup = output_lookup.stat().st_size / (1024 * 1024)
    print(f"  • {output_lookup.name:<30} ({len(zip_lookup):>9,} rows, {size_lookup:.2f} MB)")

    print("=" * 80)
    print("🎉 STEP 3 COMPLETE! Geolocation cleaning and validation finished.")
    print("=" * 80)


if __name__ == "__main__":
    main()

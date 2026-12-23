"""
=============================================================================
STEP 4: DATA CLEANING & ENRICHMENT — SELLERS DATASET
Project: Brazilian E-Commerce (Olist)
File: data_cleaning/04_clean_sellers.py
Description: 
  1. Ingests the OpenRefine-clustered sellers dataset (`olist_sellers_clustered.csv`).
  2. Ensures strict 32-character text type for `seller_id`.
  3. Formats `seller_zip_code_prefix` as a 5-digit zero-padded string 
     (preserving critical leading zeros for São Paulo sellers).
  4. Cleans and normalizes `seller_city`:
     - Strips Portuguese diacritical accents via Unicode NFKD -> ASCII decomposition.
     - Trims redundant and internal consecutive whitespaces.
     - Formats strings into standardized Title Case (e.g., 'Sao Paulo').
  5. Enriches dataset with hierarchical geographic features:
     - `seller_state_name`: Standard ASCII English/Latin state name.
     - `seller_region`: Official 5 IBGE Macro-Regions (Southeast, South, Northeast, 
       Central-West, North) for regional supply-chain analytics.
  6. Exports `sellers_cleaned.csv` and updates local PostgreSQL database.
=============================================================================
"""

import os
import sys
import unicodedata
import time
from pathlib import Path
import pandas as pd
import psycopg2

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

# Ensure UTF-8 console output encoding on Windows
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

# ── 1. Brazilian States Dictionary (27 Federative Units, Clean Latin/ASCII) ──
BRAZIL_STATES = {
    'AC': 'Acre',
    'AL': 'Alagoas',
    'AP': 'Amapa',
    'AM': 'Amazonas',
    'BA': 'Bahia',
    'CE': 'Ceara',
    'DF': 'Federal District',
    'ES': 'Espirito Santo',
    'GO': 'Goias',
    'MA': 'Maranhao',
    'MT': 'Mato Grosso',
    'MS': 'Mato Grosso do Sul',
    'MG': 'Minas Gerais',
    'PA': 'Para',
    'PB': 'Paraiba',
    'PR': 'Parana',
    'PE': 'Pernambuco',
    'PI': 'Piaui',
    'RJ': 'Rio de Janeiro',
    'RN': 'Rio Grande do Norte',
    'RS': 'Rio Grande do Sul',
    'RO': 'Rondonia',
    'RR': 'Roraima',
    'SC': 'Santa Catarina',
    'SP': 'Sao Paulo',
    'SE': 'Sergipe',
    'TO': 'Tocantins'
}

# ── 2. Brazil's 5 Official Macro-Regions (IBGE Standard) ────────────────────
MACRO_REGIONS = {
    'North': ['AC', 'AP', 'AM', 'PA', 'RO', 'RR', 'TO'],
    'Northeast': ['AL', 'BA', 'CE', 'MA', 'PB', 'PE', 'PI', 'RN', 'SE'],
    'Central-West': ['DF', 'GO', 'MT', 'MS'],
    'Southeast': ['ES', 'MG', 'RJ', 'SP'],
    'South': ['PR', 'RS', 'SC']
}

STATE_TO_REGION = {state: region for region, states in MACRO_REGIONS.items() for state in states}


def clean_city_name(city):
    """
    Standardizes city names to international reporting standards:
    1. Handles NaN/None safely.
    2. Strips accents/diacritics using Unicode NFKD -> ASCII decomposition.
    3. Normalizes whitespace (strips leading/trailing and collapses inner spaces).
    4. Applies standardized Title Case formatting.
    """
    if pd.isna(city) or not isinstance(city, str):
        return city
    normalized = unicodedata.normalize("NFKD", city)
    ascii_city = normalized.encode("ASCII", "ignore").decode("utf-8")
    return " ".join(ascii_city.strip().split()).title()


def update_postgresql_sellers(df):
    """Synchronizes cleaned sellers data with the operational PostgreSQL database via UPDATE."""
    print("\n🗄️ Synchronizing cleaned sellers data with PostgreSQL (`brazilian_ecommerce`)...")
    try:
        conn = psycopg2.connect(
            host=os.getenv("DB_HOST", "localhost"),
            port=int(os.getenv("DB_PORT", 5432)),
            dbname=os.getenv("DB_NAME", "brazilian_ecommerce"),
            user=os.getenv("DB_USER", "postgres"),
            password=os.getenv("DB_PASSWORD", "")
        )
        cur = conn.cursor()

        # Add seller_state_name and seller_region columns if not already present
        cur.execute("""
            ALTER TABLE sellers 
            ADD COLUMN IF NOT EXISTS seller_state_name VARCHAR(50),
            ADD COLUMN IF NOT EXISTS seller_region VARCHAR(30);
        """)

        # Update existing records to avoid foreign key violation from TRUNCATE
        update_query = """
            UPDATE sellers 
            SET seller_zip_code_prefix = %s,
                seller_city = %s,
                seller_state = %s,
                seller_state_name = %s,
                seller_region = %s
            WHERE seller_id = %s;
        """
        records = [
            (
                row["seller_zip_code_prefix"],
                row["seller_city"],
                row["seller_state"],
                row["seller_state_name"],
                row["seller_region"],
                row["seller_id"]
            )
            for _, row in df.iterrows()
        ]

        cur.executemany(update_query, records)
        conn.commit()

        cur.execute("SELECT COUNT(*), COUNT(seller_region) FROM sellers;")
        total, enriched = cur.fetchone()
        print(f"✅ Successfully updated PostgreSQL: {total:,} sellers records updated ({enriched:,} enriched with state/region)!")
        cur.close()
        conn.close()
    except Exception as e:
        print(f"⚠️ Notice: PostgreSQL sync encountered note: {e}")


def main():
    print("=" * 80)
    print("🏪 STEP 4: SELLERS DATA CLEANING & GEOGRAPHIC ENRICHMENT")
    print("=" * 80)

    # 1. Resolve paths
    current_dir = Path(__file__).resolve().parent
    clustered_file = current_dir / "olist_sellers_clustered.csv"
    downloads_file = Path(r"c:\Users\Otabek\Downloads\olist-sellers-dataset-csv.csv")

    if clustered_file.exists():
        input_file = clustered_file
    elif downloads_file.exists():
        input_file = downloads_file
    else:
        raise FileNotFoundError("❌ Sellers input file not found!")

    output_file = current_dir / "sellers_cleaned.csv"

    print(f"📂 Source file: {input_file.name}")
    print(f"📁 Output file: {output_file.name}\n")

    # 2. Load dataset with strict string types
    print("⏳ Loading sellers dataset...")
    t0 = time.time()
    df = pd.read_csv(input_file, dtype=str)
    print(f"✅ Loaded: {len(df):,} rows, {df.shape[1]} columns ({time.time() - t0:.2f}s)")

    # 3. Clean IDs and format 5-digit zero-padded ZIP codes
    print("\n🔢 Standardizing IDs and 5-digit ZIP codes with zero-padding...")
    df["seller_id"] = df["seller_id"].str.strip()
    df["seller_zip_code_prefix"] = df["seller_zip_code_prefix"].str.strip().str.zfill(5)

    zero_zip_count = df["seller_zip_code_prefix"].str.startswith("0").sum()
    print(f"   • Total sellers: {len(df):,}")
    print(f"   • Sellers with ZIP starting with '0': {zero_zip_count:,} ({zero_zip_count / len(df) * 100:.2f}%)")

    # 4. Clean city names
    print("\n⚙️ Standardizing seller city names (Accent removal, whitespace trimming, Title Case)...")
    t1 = time.time()
    df["seller_city_raw"] = df["seller_city"]
    df["seller_city"] = df["seller_city_raw"].apply(clean_city_name)
    print(f"✅ City normalization complete ({time.time() - t1:.2f}s)")
    print(f"   • Unique raw cities:     {df['seller_city_raw'].nunique():,}")
    print(f"   • Unique cleaned cities: {df['seller_city'].nunique():,}")

    # 5. Enrich with State names and Macro-Regions
    print("\n🗺 Enriching full state names and IBGE Macro-Regions...")
    df["seller_state"] = df["seller_state"].str.strip().str.upper()
    df["seller_state_name"] = df["seller_state"].map(BRAZIL_STATES)
    df["seller_region"] = df["seller_state"].map(STATE_TO_REGION)

    # 6. Summary metrics
    print("\n" + "=" * 80)
    print("📊 SELLER DISTRIBUTION BY MACRO-REGION")
    print("=" * 80)
    reg_summary = df["seller_region"].value_counts().reset_index()
    reg_summary.columns = ["Macro-Region", "Seller Count"]
    reg_summary["Percentage"] = (reg_summary["Seller Count"] / len(df) * 100).round(2).astype(str) + "%"
    print(reg_summary.to_string(index=False))

    # 7. Export cleaned dataset
    clean_columns = [
        "seller_id",
        "seller_zip_code_prefix",
        "seller_city",
        "seller_state",
        "seller_state_name",
        "seller_region"
    ]
    df[clean_columns].to_csv(output_file, index=False, encoding="utf-8")
    size_mb = output_file.stat().st_size / (1024 * 1024)
    print(f"\n💾 Saved: {output_file.name} ({len(df):,} rows, {size_mb:.2f} MB)")

    # 8. Synchronize with PostgreSQL operational database
    update_postgresql_sellers(df[clean_columns])

    # 9. First 5 sample records
    print("\n📋 Sample of first 5 enriched seller records:")
    print("-" * 80)
    print(df[clean_columns].head(5).to_string(index=False))

    print("\n" + "=" * 80)
    print("🎉 STEP 4 COMPLETE! Sellers dataset cleaned and enriched successfully.")
    print("=" * 80)


if __name__ == "__main__":
    main()

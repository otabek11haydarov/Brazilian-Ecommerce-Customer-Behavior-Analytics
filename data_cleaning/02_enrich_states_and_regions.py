"""
=============================================================================
STEP 2: DATA ENRICHMENT — BRAZILIAN STATES & MACRO-REGIONS HIERARCHY
Project: Brazilian E-Commerce (Olist)
File: data_cleaning/02_enrich_states_and_regions.py
Description: 
  1. Loads the cleaned dataset (`customers_cleaned.csv`) from Step 1.
  2. Maps 2-letter state codes (`SP`, `RJ`, etc.) to full standardized 
     Latin/ASCII names (`Sao Paulo`, `Rio de Janeiro`) in `customer_state_name`.
  3. Groups states into Brazil's 5 official IBGE Macro-Regions (`customer_region`)
     to enable hierarchical drill-down in Power BI / BI Dashboards.
  4. Updates `customers_cleaned.csv` with the complete enriched schema.
=============================================================================
"""

import sys
import time
from pathlib import Path
import pandas as pd

# Ensure UTF-8 output encoding on Windows console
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

# Invert dictionary for fast O(1) state-to-region lookup
STATE_TO_REGION = {state: region for region, states in MACRO_REGIONS.items() for state in states}


def main():
    print("=" * 80)
    print("🌍 STEP 2: DATA ENRICHMENT (State Names & Regional Hierarchy)")
    print("=" * 80)

    # 1. Resolve path to Step 1 output
    current_dir = Path(__file__).resolve().parent
    file_path = current_dir / "customers_cleaned.csv"

    if not file_path.exists():
        raise FileNotFoundError(
            f"❌ Step 1 output file not found: {file_path}\n"
            f"Please run '01_clean_customer_cities.py' first!"
        )

    print(f"📂 Target file to enrich: {file_path.name}\n")

    # 2. Load Step 1 output (preserving 5-digit zip codes as strings)
    print("⏳ Loading Step 1 dataset...")
    t0 = time.time()
    df = pd.read_csv(file_path, dtype={"customer_zip_code_prefix": str})
    print(f"✅ Loaded: {len(df):,} rows, {df.shape[1]} columns ({time.time() - t0:.2f}s)")

    # 3. Enrich full state names (ASCII Latin format)
    print("🗺 Enriching full state names (Standard ASCII Latin)...")
    df["customer_state_name"] = df["customer_state"].map(BRAZIL_STATES)

    # 4. Enrich official 5 IBGE macro-regions
    print("🌍 Grouping states into 5 official macro-regions (North, Northeast, Central-West, Southeast, South)...")
    df["customer_region"] = df["customer_state"].map(STATE_TO_REGION)

    # 5. Data validation checks
    null_states = df["customer_state_name"].isnull().sum()
    null_regions = df["customer_region"].isnull().sum()
    if null_states > 0 or null_regions > 0:
        print(f"⚠️ WARNING: Found {null_states} unmapped states and {null_regions} unmapped regions!")
    else:
        print("✅ Validation successful: All 27 states and 5 macro-regions mapped 100% without nulls!\n")

    # 6. Display regional customer distribution summary
    print("=" * 80)
    print("📊 CUSTOMER REGIONAL DISTRIBUTION ACROSS 5 MACRO-REGIONS")
    print("=" * 80)
    region_summary = df["customer_region"].value_counts().reset_index()
    region_summary.columns = ["Macro Region", "Customer Count"]
    region_summary["Share (%)"] = (region_summary["Customer Count"] / len(df) * 100).round(2)
    for _, row in region_summary.iterrows():
        print(f"  • {row['Macro Region']:<15}: {row['Customer Count']:>7,} customers ({row['Share (%)']}%)")

    # 7. Display sample rows showing geographic hierarchy
    print("\n📋 Sample of first 10 rows (Hierarchy: Region -> State Name -> City):")
    print("-" * 80)
    sample_cols = [
        "customer_city",
        "customer_state",
        "customer_state_name",
        "customer_region"
    ]
    print(df[sample_cols].head(10).to_string(index=False))
    print("-" * 80)

    # 8. Update customers_cleaned.csv with enriched columns
    print(f"\n💾 Updating {file_path.name} with enriched geographic fields...")
    t2 = time.time()
    final_cols = [
        "customer_id",
        "customer_unique_id",
        "customer_zip_code_prefix",
        "customer_city",
        "customer_city_raw",
        "customer_state",
        "customer_state_name",
        "customer_region"
    ]
    df[final_cols].to_csv(file_path, index=False, encoding="utf-8")
    save_time = time.time() - t2
    file_size_mb = file_path.stat().st_size / (1024 * 1024)

    print(f"🎉 STEP 2 COMPLETE! customers_cleaned.csv successfully updated ({save_time:.2f}s)")
    print(f"📄 File size: {file_size_mb:.2f} MB")
    print(f"📍 Location:  {file_path}")
    print("=" * 80)


if __name__ == "__main__":
    main()

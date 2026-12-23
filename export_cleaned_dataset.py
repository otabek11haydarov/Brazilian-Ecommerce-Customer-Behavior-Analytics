"""
Assemble all clean datasets into a single unified 'cleaned_dataset' directory:
- olist_customers_dataset.csv (Cleaned + Enriched state/region)
- olist_sellers_dataset.csv (Cleaned + Enriched state/region + 5-digit ZIPs)
- olist_geolocation_dataset.csv (Cleaned coordinates + Deduplicated)
- olist_geolocation_zip_lookup.csv (1:1 Canonical ZIP lookup for Power BI)
- olist_products_dataset.csv (Cleaned dimensions + 'other' category + 0 nulls)
- olist_order_reviews_dataset.csv (Cleaned with 'No Review' text imputation)
- olist_orders_dataset.csv (Standard verified orders)
- olist_order_items_dataset.csv (Standard verified items)
- olist_order_payments_dataset.csv (Standard verified payments)
- product_category_name_translation.csv (With 'other' category translation)
"""

import sys
import shutil
from pathlib import Path
import pandas as pd

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

PROJECT_DIR = Path(r"G:\My Drive\Data Analitics\Projects\Kaggle\brazilian-ecommerce")
NEW_FOLDER_DIR = Path(r"G:\My Drive\Data Analitics\Projects\Kaggle\New folder")

TARGET_DIRS = [
    PROJECT_DIR / "cleaned_dataset",
    NEW_FOLDER_DIR / "cleaned_dataset"
]

DATA_CLEANING_DIR = PROJECT_DIR / "data_cleaning"
RAW_DATA_DIR = PROJECT_DIR / "data"

for target_dir in TARGET_DIRS:
    target_dir.mkdir(parents=True, exist_ok=True)
    print(f"📁 Target directory ready: {target_dir}")

# 1. Customers
print("\n Processing Customers...")
df_cust = pd.read_csv(DATA_CLEANING_DIR / "customers_cleaned.csv", dtype={"customer_zip_code_prefix": str})
for td in TARGET_DIRS:
    df_cust.to_csv(td / "olist_customers_dataset.csv", index=False, encoding="utf-8")
print(f"   ✅ Saved olist_customers_dataset.csv ({len(df_cust):,} rows)")

# 2. Sellers
print("\n Processing Sellers...")
df_sellers = pd.read_csv(DATA_CLEANING_DIR / "sellers_cleaned.csv", dtype={"seller_zip_code_prefix": str})
for td in TARGET_DIRS:
    df_sellers.to_csv(td / "olist_sellers_dataset.csv", index=False, encoding="utf-8")
print(f"   ✅ Saved olist_sellers_dataset.csv ({len(df_sellers):,} rows)")

# 3. Geolocation Cleaned
print("\n Processing Geolocation (Cleaned)...")
df_geo = pd.read_csv(DATA_CLEANING_DIR / "geolocation_cleaned.csv", dtype={"geolocation_zip_code_prefix": str})
for td in TARGET_DIRS:
    df_geo.to_csv(td / "olist_geolocation_dataset.csv", index=False, encoding="utf-8")
print(f"   ✅ Saved olist_geolocation_dataset.csv ({len(df_geo):,} rows)")

# 4. Geolocation ZIP Lookup (1:1 Canonical for Power BI)
print("\n Processing Geolocation ZIP Lookup (1:1)...")
df_geo_zip = pd.read_csv(DATA_CLEANING_DIR / "geolocation_zip_lookup.csv", dtype={"geolocation_zip_code_prefix": str})
for td in TARGET_DIRS:
    df_geo_zip.to_csv(td / "olist_geolocation_zip_lookup.csv", index=False, encoding="utf-8")
print(f"   ✅ Saved olist_geolocation_zip_lookup.csv ({len(df_geo_zip):,} rows)")

# 5. Products Cleaned
print("\n Processing Products...")
df_prod = pd.read_csv(DATA_CLEANING_DIR / "products_cleaned.csv")
for td in TARGET_DIRS:
    df_prod.to_csv(td / "olist_products_dataset.csv", index=False, encoding="utf-8")
print(f"   ✅ Saved olist_products_dataset.csv ({len(df_prod):,} rows)")

# 6. Order Reviews Cleaned
print("\n Processing Order Reviews...")
df_rev = pd.read_csv(DATA_CLEANING_DIR / "order_reviews_cleaned.csv")
for td in TARGET_DIRS:
    df_rev.to_csv(td / "olist_order_reviews_dataset.csv", index=False, encoding="utf-8")
print(f"   ✅ Saved olist_order_reviews_dataset.csv ({len(df_rev):,} rows)")

# 7. Orders
print("\n Copying Orders...")
for td in TARGET_DIRS:
    shutil.copy2(RAW_DATA_DIR / "olist_orders_dataset.csv", td / "olist_orders_dataset.csv")
print("   ✅ Copied olist_orders_dataset.csv")

# 8. Order Items
print("\n Copying Order Items...")
for td in TARGET_DIRS:
    shutil.copy2(RAW_DATA_DIR / "olist_order_items_dataset.csv", td / "olist_order_items_dataset.csv")
print("   ✅ Copied olist_order_items_dataset.csv")

# 9. Order Payments
print("\n Copying Order Payments...")
for td in TARGET_DIRS:
    shutil.copy2(RAW_DATA_DIR / "olist_order_payments_dataset.csv", td / "olist_order_payments_dataset.csv")
print("   ✅ Copied olist_order_payments_dataset.csv")

# 10. Category Translation (with 'other' appended)
print("\ Processing Category Translation...")
df_trans = pd.read_csv(RAW_DATA_DIR / "product_category_name_translation.csv")
if not (df_trans["product_category_name"] == "other").any():
    other_row = pd.DataFrame([{
        "product_category_name": "other",
        "product_category_name_english": "other / not specified"
    }])
    df_trans = pd.concat([df_trans, other_row], ignore_index=True)
for td in TARGET_DIRS:
    df_trans.to_csv(td / "product_category_name_translation.csv", index=False, encoding="utf-8")
print(f"   ✅ Saved product_category_name_translation.csv ({len(df_trans):,} categories)")

print("\n" + "=" * 80)
print("🎉 ALL 10 CLEANED DATASETS EXPORTED SUCCESSFULLY TO 'cleaned_dataset'!")
print("=" * 80)

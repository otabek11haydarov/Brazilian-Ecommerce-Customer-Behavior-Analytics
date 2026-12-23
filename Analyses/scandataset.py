"""
=============================================================================
Brazilian E-Commerce (Olist) Dataset Scanner & Inspector
Fayl: scandataset.py
Tavsif: Barcha 9 ta datasetni o'zgaruvchilarga yuklash, tiplarni to'g'irlash
        va qulay vizual jadval (Table View) ko'rinishida tahlil qilish.
=============================================================================
"""

import sys
from pathlib import Path

# UTF-8 konsol chiqishi (Windows uchun)
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

# ── 1. Asosiy Kutubxonalar Importi ──────────────────────────────────────────
import pandas as p
import numpy as nm
import matplotlib.pyplot as plt
import seaborn as sns

# Standart qisqartmalar bilan ham ishlash uchun qulaylik
pd = p
np = nm

# Vizual grafiklar uchun sozlamalar (Seaborn & Matplotlib)
sns.set_theme(style="whitegrid", palette="muted")
plt.rcParams["figure.figsize"] = (10, 6)
plt.rcParams["font.size"] = 11

# Pandas konsol jadval ko'rinishini (Table View) qulaylashtirish
p.set_option("display.max_columns", None)
p.set_option("display.width", 1000)
p.set_option("display.max_colwidth", 40)
p.set_option("display.float_format", lambda x: f"{x:,.2f}")

# ── 2. Fayl Yo'llarini Aniqlash (Avtomatik moslashuvchan) ────────────────────
CURRENT_DIR = Path(__file__).resolve().parent

# Skript asosiy papkada yoki Analyses/ ichida bo'lsa ham data/ ni to'g'ri topadi:
if (CURRENT_DIR / "data").exists():
    DATA_DIR = CURRENT_DIR / "data"
elif (CURRENT_DIR.parent / "data").exists():
    DATA_DIR = CURRENT_DIR.parent / "data"
else:
    DATA_DIR = Path(r"G:\My Drive\Data Analitics\Projects\Kaggle\brazilian-ecommerce\data")

if not DATA_DIR.exists():
    raise FileNotFoundError(f"Ma'lumotlar papkasi topilmadi: {DATA_DIR}")

print("⏳ Barcha 9 ta dataset o'zgaruvchilarga yuklanmoqda...")

# ── 3. Barcha Datasetlarni O'zgaruvchilarga Yuklash ─────────────────────────
# Eslatma: Pochta indekslarining (0 bilan boshlanuvchi) nollari tushib qolmasligi uchun
# zip_code ustunlari qat'iy str (matn) sifatida o'qiladi.

customers = p.read_csv(
    DATA_DIR / "olist_customers_dataset.csv",
    dtype={"customer_zip_code_prefix": str}
)

geolocation = p.read_csv(
    DATA_DIR / "olist_geolocation_dataset.csv",
    dtype={"geolocation_zip_code_prefix": str}
)

order_items = p.read_csv(
    DATA_DIR / "olist_order_items_dataset.csv",
    parse_dates=["shipping_limit_date"]
)

order_payments = p.read_csv(
    DATA_DIR / "olist_order_payments_dataset.csv"
)

order_reviews = p.read_csv(
    DATA_DIR / "olist_order_reviews_dataset.csv",
    parse_dates=["review_creation_date", "review_answer_timestamp"]
)

orders = p.read_csv(
    DATA_DIR / "olist_orders_dataset.csv",
    parse_dates=[
        "order_purchase_timestamp",
        "order_approved_at",
        "order_delivered_carrier_date",
        "order_delivered_customer_date",
        "order_estimated_delivery_date"
    ]
)

products = p.read_csv(
    DATA_DIR / "olist_products_dataset.csv"
)

sellers = p.read_csv(
    DATA_DIR / "olist_sellers_dataset.csv",
    dtype={"seller_zip_code_prefix": str}
)

category_translation = p.read_csv(
    DATA_DIR / "product_category_name_translation.csv"
)

# Barcha datasetlar lug'ati (tsikllar va umumiy tahlil uchun)
DATASETS = {
    "orders": orders,
    "order_items": order_items,
    "order_payments": order_payments,
    "order_reviews": order_reviews,
    "customers": customers,
    "products": products,
    "sellers": sellers,
    "geolocation": geolocation,
    "category_translation": category_translation
}

print("✅ Barcha 9 ta dataset muvaffaqiyatli yuklandi!\n")


# ── 4. Qulay va Chiroyli Table View Funksiyalari ───────────────────────────

def overview():
    """
    Barcha 9 ta dataset bo'yicha umumiy chiroyli jadval ko'rinishidagi xulosa:
    Qatorlar, Ustunlar, Bo'sh (Null) qiymatlar, Dublikatlar va Xotira hajmi.
    """
    summary_data = []
    for name, df in DATASETS.items():
        total_rows = len(df)
        total_cols = df.shape[1]
        null_count = df.isnull().sum().sum()
        null_pct = (null_count / (total_rows * total_cols)) * 100 if total_rows * total_cols > 0 else 0
        dup_count = df.duplicated().sum()
        mem_mb = df.memory_usage(deep=True).sum() / (1024 * 1024)

        summary_data.append({
            "Jadval nomi": name,
            "Qatorlar": f"{total_rows:,}",
            "Ustunlar": total_cols,
            "Bo'sh qiymatlar": f"{null_count:,} ({null_pct:.1f}%)",
            "Dublikat qatorlar": f"{dup_count:,}",
            "Xotira (MB)": f"{mem_mb:.2f} MB"
        })

    summary_df = p.DataFrame(summary_data)
    
    print("=" * 95)
    print("📊 BRAZILIAN E-COMMERCE (OLIST) — BARCHA JADVALLAR UMUMIY KO'RINISHI")
    print("=" * 95)
    print(summary_df.to_string(index=False))
    print("=" * 95 + "\n")


def view(df_or_name, n=5):
    """
    Istalgan jadvalni chiroyli va batafsil ko'rish funksiyasi.
    Misol: view(orders) yoki view('orders')
    """
    if isinstance(df_or_name, str):
        if df_or_name not in DATASETS:
            print(f"'{df_or_name}' nomli jadval topilmadi! Mavjudlari: {list(DATASETS.keys())}")
            return
        df = DATASETS[df_or_name]
        name = df_or_name
    else:
        df = df_or_name
        name = [k for k, v in DATASETS.items() if v is df]
        name = name[0] if name else "Dataset"

    print("\n" + "═" * 80)
    print(f"📋 JADVAL: {name.upper()} | O'lchami: {df.shape[0]:,} qator × {df.shape[1]} ustun")
    print("═" * 80)

    # 1. Ustunlar profili (Metadata)
    col_info = []
    for col in df.columns:
        null_cnt = df[col].isnull().sum()
        null_pct = (null_cnt / len(df)) * 100
        unique_cnt = df[col].nunique()
        sample_val = df[col].dropna().iloc[0] if not df[col].dropna().empty else "None"
        sample_str = str(sample_val)
        if len(sample_str) > 25:
            sample_str = sample_str[:22] + "..."

        col_info.append({
            "Ustun": col,
            "Turi (dtype)": str(df[col].dtype),
            "Bo'sh (Null)": f"{null_cnt:,} ({null_pct:.1f}%)",
            "Unikal": f"{unique_cnt:,}",
            "Namuna": sample_str
        })

    col_df = p.DataFrame(col_info)
    print(col_df.to_string(index=False))

    # 2. Boshlang'ich n ta qator namunasi
    print("\n" + "─" * 80)
    print(f"Dastlabki {n} ta qator (Head):")
    print("─" * 80)
    print(df.head(n))
    print("═" * 80 + "\n")


# ── 5. Skript To'g'ridan-to'g'ri Ishga Tushganda ─────────────────────────────
if __name__ == "__main__":
    overview()
    view(customers, n=5)
    view(orders)
    view(order_items)
    view(order_payments)
    view(order_reviews)
    view(products)
    view(sellers)
    view(geolocation)
    view(category_translation)
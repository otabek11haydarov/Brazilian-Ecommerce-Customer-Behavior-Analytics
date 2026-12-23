# """
# =============================================================================
# Data Cleaning Module: Customer Cities Standardization
# Loyiha: Brazilian E-Commerce (Olist)
# Fayl: data_cleaning/clean_customer_cities.py
# Tavsif: Customers datasetidagi shahar nomlarini aksentlardan tozalash (ASCII),
#         ortiqcha bo'sh joylarni kesish va xalqaro Title Case formatiga
#         keltirish orqali tozalangan datasetni yaratish.
# =============================================================================
# """

# import sys
# import unicodedata
# import time
# from pathlib import Path
# import pandas as pd

# # UTF-8 konsol chiqishi (Windows uchun)
# if sys.platform == "win32":
#     try:
#         sys.stdout.reconfigure(encoding="utf-8")
#     except Exception:
#         pass


# def clean_city_name(city):
#     """
#     Shahar nomini tozalash funksiyasi:
#     1. Bo'sh qiymatlarni (NaN/None) xavfsiz o'tkazib yuboradi.
#     2. Aksent va diakritik belgilarni olib tashlaydi (NFKD -> ASCII).
#         Masalan: 'são paulo' -> 'sao paulo', 'olivença' -> 'olivenca'.
#     3. Boshi, oxiri va o'rtasidagi ortiqcha bo'shliqlarni kesadi (Trim & Collapse).
#     4. Xalqaro formatga moslab har bir so'zni bosh harfga (Title Case) aylantiradi.
#     """
#     if pd.isna(city) or not isinstance(city, str):
#         return city
    
#     # Aksentlarni tozalash
#     normalized = unicodedata.normalize("NFKD", city)
#     ascii_city = normalized.encode("ASCII", "ignore").decode("utf-8")
    
#     # Bo'shliqlarni tozalash va Title Case
#     cleaned = " ".join(ascii_city.strip().split()).title()
#     return cleaned


# def main():
#     print("=" * 75)
#     print("🧹 DATA CLEANING: Customers Dataset Shahar Nomlarini Standartlashtirish")
#     print("=" * 75)

#     # 1. Fayl yo'llarini aniqlash
#     current_dir = Path(__file__).resolve().parent
#     project_root = current_dir.parent

#     # Data papkasini qidirish
#     if (project_root / "data").exists():
#         input_file = project_root / "data" / "olist_customers_dataset.csv"
#     elif (current_dir / "data").exists():
#         input_file = current_dir / "data" / "olist_customers_dataset.csv"
#     else:
#         input_file = Path(r"G:\My Drive\Data Analitics\Projects\Kaggle\brazilian-ecommerce\data\olist_customers_dataset.csv")

#     output_file = current_dir / "customers_cleaned.csv"

#     if not input_file.exists():
#         raise FileNotFoundError(f"❌ Kiritish fayli topilmadi: {input_file}")

#     print(f"📂 Kiritish fayli:  {input_file.name}")
#     print(f"📁 Saqlash manzili: {output_file.name}\n")

#     # 2. Datasetni yuklash (zip kodlar 5 xonali str holida o'qiladi)
#     print("⏳ Dataset xotiraga yuklanmoqda...")
#     t0 = time.time()
#     df = pd.read_csv(input_file, dtype={"customer_zip_code_prefix": str})
#     load_time = time.time() - t0
#     print(f"✅ Yuklandi: {len(df):,} ta qator, {df.shape[1]} ta ustun ({load_time:.2f}s)")

#     # 3. Shahar nomlarini tozalash
#     print("⚙️ Shahar nomlari tozalanmoqda (Accent removal + Whitespace trim + Title Case)...")
#     t1 = time.time()
    
#     # Asl holatini solishtirish uchun saqlab qolamiz:
#     df["customer_city_raw"] = df["customer_city"]
    
#     # Tozalangan shahar nomini asosiy ustunga yozamiz:
#     df["customer_city"] = df["customer_city_raw"].apply(clean_city_name)
#     clean_time = time.time() - t1
#     print(f"✅ Tozalash yakunlandi ({clean_time:.2f}s)!\n")

#     # 4. Solishtirish statistikasi (Before vs After)
#     print("=" * 75)
#     print("🔍 SOLISHTIRISH VA STATISTIKA (BEFORE vs AFTER)")
#     print("=" * 75)
#     print(f"  • Jami qatorlar soni:              {len(df):,}")
#     print(f"  • Asl takrorlanmas shaharlar:      {df['customer_city_raw'].nunique():,} ta")
#     print(f"  • Tozalangan takrorlanmas shaharlar: {df['customer_city'].nunique():,} ta")
#     print(f"  • Bo'sh (Null) qiymatlar:          {df['customer_city'].isnull().sum()} ta")

#     print("\n📋 Dastlabki 10 ta qator namunasi:")
#     print("-" * 75)
#     sample_df = df[["customer_id", "customer_zip_code_prefix", "customer_city_raw", "customer_city", "customer_state"]].head(10)
#     print(sample_df.to_string(index=False))
#     print("-" * 75)

#     # 5. Tozalangan datasetni CSV formatida saqlash
#     print(f"\n💾 Tozalangan dataset faylga yozilmoqda: {output_file.name}...")
#     t2 = time.time()
    
#     # Yakuniy tartibli ustunlar
#     final_cols = [
#         "customer_id",
#         "customer_unique_id",
#         "customer_zip_code_prefix",
#         "customer_city",
#         "customer_city_raw",
#         "customer_state"
#     ]
#     df[final_cols].to_csv(output_file, index=False, encoding="utf-8")
#     save_time = time.time() - t2

#     file_size_mb = output_file.stat().st_size / (1024 * 1024)
#     print(f"🎉 MUVAFFAQISATLI SAQLANDI! ({save_time:.2f}s)")
#     print(f"📄 Fayl hajmi: {file_size_mb:.2f} MB")
#     print(f"📍 To'liq manzil: {output_file}")
#     print("=" * 75)


# if __name__ == "__main__":
#     main()


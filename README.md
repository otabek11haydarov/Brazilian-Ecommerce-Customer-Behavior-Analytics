# E-Commerce Customer Behavior Analytics — Brazilian Olist Marketplace (2016–2018)

**Author:** Otabek Haydarov (`otabek11.haydarov@gmail.com` | Telegram: `@iotabek11`)  
**Tech Stack:** PostgreSQL 16 · Python (`pandas`, `numpy`, `psycopg2`, `matplotlib`, `python-docx`) · OpenRefine (GREL & Key Collision Clustering) · Microsoft Excel (Power Query M, Power Pivot xVelocity, Statistical Modeling) · Microsoft Power BI (Star Schema & DAX) · Reveal.js Interactive HTML Deck

---

## Executive Summary (Answer-First)

**Core Business Question:** *How do customer segments, regional supply-demand dynamics, payment financing, and delivery SLA performance shape order value (AOV) and repeat purchasing on Olist?*

Across **99,441 orders** (**96,096 unique buyers**) generating **R$ 15,843,553.24** in itemized gross revenue (**R$ 16,008,872.12** in checkout payments; **+139.42%** like-for-like Jan–Aug YoY growth; **97.02%** fulfillment completion), marketplace growth is overwhelmingly acquisition-driven: **96.88% (93,099)** of buyers purchase only once (**3.12%** repeat rate), keeping CLV (**R$ 164.87**) nearly identical to single-order AOV (**R$ 159.33**). Basket size is unlocked by **10-month credit card installments** (**R$ 415.09** average — **3.7×** higher than 1-month checkouts), whereas customer satisfaction is governed by logistics reliability: delayed deliveries (**8.11%**, concentrated in North **22.59d** and Northeast **20.01d**) trigger a severe **-1.72 ★** rating drop (**4.29 ★ → 2.57 ★**).

### Reconciled End-to-End KPI Snapshot

| KPI Metric | Data Grain & Source | Verified Value | Reconciliation & Behavioral Context |
| :--- | :--- | ---: | :--- |
| **Gross Itemized Revenue** | `order_items` (112,650 items) | **R$ 15,843,553.24** | R$ 13,591,643.70 net product + R$ 2,251,909.54 freight (98,666 itemized orders) |
| **Checkout Payment Value** | `order_payments` (103,886 txns) | **R$ 16,008,872.12** | 99,440 paid orders; exact R$ 165,318.88 (1.03%) gap on 775 canceled/unavailable orders |
| **Order Volume & Completion** | `orders` (99,441 headers) | **97.02% Completed** | 96,478 Completed · 1,729 In Progress (1.74%) · 1,234 Canceled/Unavailable (1.24%) |
| **Average Order Value (AOV)** | All vs. Itemized Orders | **R$ 159.33 / R$ 160.58** | R$ 159.33 across all 99,441 orders; R$ 160.58 across 98,666 itemized orders |
| **Like-for-Like YoY Growth** | Jan–Aug 2018 vs. Jan–Aug 2017 | **+139.42%** | R$ 8,643,531.14 vs. R$ 3,610,270.15; Nov 2017 Black Friday peak R$ 1,179,144 (8.6× Jan 2017) |
| **Unique Buyers & Retention** | `customers` (`customer_unique_id`) | **96,096 · 3.12% Repeat** | 2,997 repeat buyers (3,345 orders) vs. 93,099 one-time buyers (96.88%); CLV R$ 164.87 |
| **Payment & Financing Lever** | `order_payments` (avg 2.85 mo) | **78.34% Credit Card** | Boleto 17.92% (100% single); Voucher 79.3% split; 10-mo avg R$ 415.09 (3.7× 1-mo R$ 112.42) |
| **Delivery SLA & Sentiment** | 96,476 delivered · 99,224 reviews | **12.56d · 91.89% SLA** | Overall 4.09 ★; On-Time 4.29 ★ (88,649) vs. Delayed 2.57 ★ (7,827; **-1.72 ★** penalty) |

---

## Key Visual Highlights

### 1. Relational Database Architecture (9 Tables · 1,550,922 Raw Rows)
![Nine-Table Entity Relationship Diagram](erd.png)

### 2. Power BI Executive Growth & Geographic Concentration (Pages 1 & 2)
![Power BI Pages 1 and 2 Visuals](figures/fig3_pbi_pages1_2.png)

### 3. Installment Financing Lift & Regional Logistics SLA Penalty (Pages 3 & 4)
![Power BI Pages 3 and 4 Visuals](figures/fig4_pbi_pages3_4.png)

### 4. Excel Behavioral Dayparting & Multi-Tender Payment Splits
![Excel Behavioral PivotCharts](figures/fig2_excel_behavioral.png)

---

## Repository Structure & Deliverables

| Path | Deliverable / Role |
| :--- | :--- |
| [`IndividualProject.pbix`](IndividualProject.pbix) | **4-Page Interactive Power BI Report** (`Executive Summary`, `Customer Segment`, `Product & Payment`, `Logistics & Delivery`) with 9-table Star Schema, `Dim_Calendar`, and 13+ verified DAX measures *(Git LFS)* |
| [`IndividualProjectExcel.xlsx`](IndividualProjectExcel.xlsx) | **Excel Power Query (12-Step ETL), Power Pivot 4-Table Model (415,418 rows)**, `order_items_analys` descriptive & Tukey IQR outlier audit (`N = 112,650`), `Top 20 Sells` (`XLOOKUP`/`LARGE`/`SUMIF`/`COUNTIF`), and `PivotChart&Table` *(Git LFS)* |
| [`Project_Documentation_Final.pdf`](Project_Documentation_Final.pdf) | **16-Page Submission-Ready Technical Report (PDF)** covering ERD, Data Governance, Row Bridge, Power Query M, Excel stats, Power BI DAX, 11 Findings, 5 Recommendations, and Parity Audit |
| [`Project_Documentation_Final.docx`](Project_Documentation_Final.docx) | Editable Word version of the 16-page technical report (generated programmatically via [`build_documentation.py`](build_documentation.py)) |
| [`PROJECT_DOCUMENTATION.md`](PROJECT_DOCUMENTATION.md) | Concise Markdown mirror of Executive Summary, 11 Findings, 5 Recommendations, and AI Disclosure |
| [`Otabek_Haydarov_Ecommerce_Presentation.html`](Otabek_Haydarov_Ecommerce_Presentation.html) | **20-Slide Interactive Reveal.js HTML Presentation** with 14 custom SVG charts, 27-state Brazil choropleth map, tooltips, and speaker notes (offline-ready) |
| [`data/`](data/) | Raw unmodified Kaggle Olist dataset — 9 CSV files (`1,550,922` rows; `olist_geolocation_dataset.csv` tracked via Git LFS) |
| [`cleaned_dataset/`](cleaned_dataset/) | Canonical cleaned dataset — 10 CSV files including `19,011`-ZIP 1:1 centroid lookup (`olist_geolocation_zip_lookup.csv`) and `72`-row English category translation |
| [`data_cleaning/`](data_cleaning/) | Modular Python cleaning pipeline (`01_clean_customer_cities.py` through `08_clean_orders.py`) for Unicode NFKD normalization, `.zfill(5)` leading-zero CEP protection, IBGE macro-region enrichment, GPS bounding-box filtering, and PostgreSQL sync |
| [`create_tables.sql`](create_tables.sql) · [`schema.dbml`](schema.dbml) | PostgreSQL DDL schema with strict `VARCHAR(5)` postal prefixes, foreign keys, B-Tree indexes, and DBML ERD source |
| [`load_data.py`](load_data.py) · [`db_connect.py`](db_connect.py) | Bulk PostgreSQL `COPY FROM STDIN` loader and environment-variable DB connector (`.env.example` provided) |
| [`export_cleaned_dataset.py`](export_cleaned_dataset.py) · [`scandataset.py`](scandataset.py) | Unified cleaned dataset exporter and interactive dataset profiler |
| [`build_documentation.py`](build_documentation.py) | Reproducible `python-docx` + `matplotlib` (220 DPI) report & figure automation script |

---

## Top 5 Strategic Recommendations

| # | Strategic Action | Empirical Grounding | Quantified Target KPI |
| :-: | :--- | :--- | :--- |
| **1** | **Launch Day-30 Post-Delivery Replenishment & Split-Voucher Loop** | 96.88% one-time buyers; Health & Beauty (#1, R$ 1.44M) & Bed Bath Table (#3, R$ 1.24M); 79.3% Voucher+Card split usage | Lift Repeat Rate **3.12% → 6.0%+** (+R$ 478K+ organic gross revenue) |
| **2** | **Deploy North/Northeast 3PL Cross-Dock Hubs & Regional Seller Onboarding** | North (22.59d; 0.16% sellers) & NE (20.01d; 85.7% SLA; 1.81% sellers) vs. SE (10.75d; 73.89% sellers); -1.72 ★ late drop | Cut North/NE lead time **< 14.0 days**; lift NE SLA **85.7% → ≥ 93.0%** |
| **3** | **Surface 6–10 Month Financing Badges on R$ 200+ Carts & Instant Slip Rails** | 10-mo avg ticket R$ 415.09 (3.7× 1-mo R$ 112.42); Credit Card 78.34% value; Boleto 17.92% value | Expand all-order AOV **R$ 159.33 → R$ 180.00+** (+13% lift) |
| **4** | **Daypart Promo Pushes & Paid Retargeting to 12:00–22:00 Window** | 77.64% (77,201) of orders placed 12:00–05:59; Afternoon peaks at ~6,394 orders/hr (38.58%) | **+10–15%** promo conversion & **-12%** wasted morning ad spend |
| **5** | **Lock Pre-Peak Carrier Surge SLAs & Automated Low-Stock Buffers** | Nov 2017 dip (85.69% SLA), Mar 2018 crisis (78.64% SLA / 16.95d), 609 Unavailable + 625 Canceled orders (R$ 165.3K gap) | Sustain **≥ 95.0%** On-Time SLA, **≥ 4.25 ★** rating & **< 0.30%** stockouts |

---

## Reproducible Setup & Execution Order

```bash
# 1. Clone repository and pull Git LFS deliverables (.pbix, .xlsx, raw geolocation CSV)
git clone https://github.com/otabek11haydarov/Brazilian-Ecommerce-Customer-Behavior-Analytics.git
cd Brazilian-Ecommerce-Customer-Behavior-Analytics
git lfs pull

# 2. Configure Python environment and PostgreSQL credentials
python -m venv .venv
.venv\Scripts\activate            # Windows PowerShell
pip install -r requirements.txt
copy .env.example .env            # Edit .env with your local PostgreSQL password

# 3. Create PostgreSQL schema, load raw CSVs, and run cleaning pipeline
python load_data.py
python data_cleaning/01_clean_customer_cities.py
python data_cleaning/02_enrich_states_and_regions.py
python data_cleaning/03_clean_geolocation.py
python data_cleaning/04_clean_sellers.py
python data_cleaning/05_clean_products.py
python data_cleaning/06_clean_reviews.py
python data_cleaning/07_clean_payments.py
python data_cleaning/08_clean_orders.py
python export_cleaned_dataset.py
```

---

## Data Source & License
- **Source:** [Brazilian E-Commerce Public Dataset by Olist (Kaggle)](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) (CC BY-NC-SA 4.0).
- **Privacy & Governance:** All customer, order, and seller identifiers are anonymized 32-character hexadecimal hashes; database credentials are externalized via `.env` (excluded from version control).

# E-Commerce Customer Behavior Analytics — Final Technical Report

**Author:** Otabek Haydarov (Group 25-301 DA) | **Instructor:** Lochinbek Uzoqov  
**Course:** Data Analytics (Semester 1: Excel & Microsoft Power BI, 2026–2027) | **Topic #2**  
**Date:** December 14, 2026 | **Artifacts:** `Project_Documentation_Final.docx`, `IndividualProjectExcel.xlsx`, `IndividualProject.pbix`, `Otabek_Haydarov_Ecommerce_Presentation.html`

---

## Executive Summary (Answer-First)
Across **99,441 orders** (**96,096 unique buyers**) generating **R\$ 15,843,553.24** in itemized gross revenue (**R\$ 16,008,872.12** checkout payments; **+139.42%** like-for-like Jan–Aug YoY growth; **97.02%** completed), growth is acquisition-driven: **96.88% (93,099)** of customers buy only once (**3.12%** repeat rate), keeping CLV (**R\$ 164.87**) near all-order AOV (**R\$ 159.33**; **R\$ 160.58** across `98,666` itemized orders). Basket size scales **3.7x** via 10-month installments (**R\$ 415.09** across `5,328` payment transactions vs. **R\$ 112.42** across `52,546` 1-month transactions), while late deliveries (**8.11%**) concentrated in the North (**22.59d**) and Northeast (**20.01d**) trigger a **-1.72 ★** review collapse (**4.29 ★ -> 2.57 ★**).

| KPI Metric | Grain & Source | Verified Value | Context |
| :--- | :--- | :--- | :--- |
| **Gross Itemized Revenue** | `order_items (112,650 items)` | **R\$ 15,843,553.24** | R\$ 13,591,643.70 product + R\$ 2,251,909.54 freight (98,666 orders) |
| **Checkout Payment Value** | `order_payments (103,886 txns)` | **R\$ 16,008,872.12** | 99,440 paid orders; R\$ 165,318.88 (1.03%) gap on 775 canceled/unavail. |
| **Order Volume & Fulfillment** | `orders (99,441 headers)` | **97.02% Completed** | 96,478 Completed | 1,729 In Progress (1.74%) | 1,234 Failed (1.24%) |
| **Average Order Value (AOV)** | `All vs. Itemized Orders` | **R\$ 159.33 / R\$ 160.58** | R\$ 159.33 across all 99,441 orders; R\$ 160.58 across 98,666 itemized |
| **Like-for-Like YoY Growth** | `Jan–Aug 2018 vs. Jan–Aug 2017` | **+139.42%** | R\$ 8,643,531.14 vs. R\$ 3,610,270.15; Nov 2017 peak R\$ 1,179,144 (8.6x) |
| **Unique Buyers & Retention** | `customers (customer_unique_id)` | **96,096 | 3.12% Repeat** | 2,997 repeat buyers (3,345 orders) vs. 93,099 one-time (96.88%); CLV R\$ 164.87 |
| **Payment & Financing Lever** | `order_payments (avg 2.85 mo)` | **78.34% Credit Card** | Boleto 17.92%; 10-mo avg R\$ 415.09 (5,328 txns) = 3.7x 1-mo R\$ 112.42 (52,546) |
| **Delivery SLA & Sentiment** | `96,476 delivered | 99,224 rev.` | **12.56d | 91.89% SLA** | Overall 4.09 ★; On-Time 4.29 ★ (88,649) vs. Delayed 2.57 ★ (7,827; -1.72 ★) |

## Eleven Evidence-Backed Analytical Findings (Section 7)

### Finding F-01 — Rapid 8.6x Marketplace Scaling & +139.42% Like-for-Like YoY Growth
- **Metric & Scope:** Monthly Gross Itemized Revenue (`order_items`, `N = 112,650` items across `99,441` total orders) from Jan 2017 through Aug 2018.
- **Evidence:** Monthly gross revenue expanded **8.6x** from **R\$ 137,188** in Jan 2017 to a Black Friday peak of **R\$ 1,179,144** in Nov 2017, sustaining over **R\$ 1.0M/month** throughout Jan–Aug 2018. On an equal 8-month comparison (Jan–Aug 2018 **R\$ 8,643,531.14** vs. Jan–Aug 2017 **R\$ 3,610,270.15**), revenue grew **+139.42%** while maintaining a **97.02% (`96,478` orders)** completion rate.
- **Business Implication:** Olist achieved product-market scale and sustained post-Black-Friday demand plateaus; growth focus must now shift from pure customer acquisition toward unit economics, retention, and pre-peak carrier capacity.

### Finding F-02 — Checkout-to-Item Variance (R\$ 165,318.88 / 1.03%) Pinpoints Pre-Shipment Stockout Leakage
- **Metric & Scope:** Cross-table reconciliation between `order_payments` (`103,886` transactions; `99,440` paid orders) and `order_items` (`112,650` items; `98,666` itemized orders).
- **Evidence:** Recorded checkout settlements total **R\$ 16,008,872.12** (`R\$ 16.01M`), exceeding itemized gross revenue of **R\$ 15,843,553.24** (`R\$ 13,591,643.70` product + **R\$ 2,251,909.54** freight) by exactly **R\$ 165,318.88 (1.03%)**. This gap belongs to **775 paid orders** classified as `Canceled` (`625` total) or `Unavailable` (`609` total) that never progressed to line-item fulfillment, explaining why all-order AOV is **R\$ 159.33** versus **R\$ 160.58** across itemized orders.
- **Business Implication:** Eliminating merchant stockouts (`609` unavailable orders) via real-time inventory synchronization directly recovers ~R\$ 100K+ in paid demand that buyers already committed at checkout.

### Finding F-03 — Extreme Southeast & São Paulo Concentration Creates Structural Supply-Demand Asymmetry
- **Metric & Scope:** Gross revenue, customer count (`customers`), and active merchant footprint (`sellers`, `N = 3,095`) across 27 states and 5 IBGE macro-regions.
- **Evidence:** The **Southeast generates 64.58% (R\$ 10,232,324)** of national revenue, led by **São Paulo at 37.38% (R\$ 5,921,678 across `40,302` unique buyers)**; the Top 3 states (**SP, RJ 13.44%, MG 11.72%**) represent **62.54%** of sales (versus **R\$ 10.1K** in Roraima). Supply is even more concentrated: **73.89% (`2,287`) of sellers** reside in the Southeast and **21.58% (`668`)** in the South, leaving Northeast (**11.87% revenue vs. 1.81% sellers**) and North (**2.59% revenue vs. 0.16% sellers**) severely undersupplied.
- **Business Implication:** Over-reliance on Southeast sellers forces cross-country parcel transit into northern states, inflating freight ratios and doubling delivery wait times in high-potential growth regions.

### Finding F-04 — Single-Order Retention Bottleneck (96.88% One-Time Buyers) Compresses CLV Near AOV
- **Metric & Scope:** Longitudinal buyer tracking via `customers.customer_unique_id` (`N = 96,096` true buyers across `99,441` orders).
- **Evidence:** Exactly **93,099 unique customers (96.88%)** purchased only once, leaving just **2,997 returning buyers (3.12% repeat rate)** accounting for `3,345` repeat orders. Consequently, Customer Lifetime Value (**R\$ 164.87**) sits barely **3.48% above** single-order AOV (**R\$ 159.33**) despite strong overall review sentiment (**4.09 ★** across `99,224` reviews).
- **Business Implication:** Acquisition without lifecycle CRM leaves Olist's largest revenue lever untapped: lifting the repeat rate from `3.12%` to `6.0%+` (~2,770 additional returning buyers) unlocks **~R\$ 478K+** in gross revenue at near-zero CAC.

### Finding F-05 — Category Pareto Concentration: Top 10 Categories (13.9%) Generate 62.32% of Gross Revenue
- **Metric & Scope:** Product revenue distribution across `72` English-translated categories (`112,650` sold items; `610` blank SKUs mapped to `'other'`).
- **Evidence:** The **Top 5 categories capture 39.16% (R\$ 6.20M)** and the **Top 10 categories (13.9%) capture 62.32% (R\$ 9,874,243.32)** of itemized revenue. Five categories surpass R\$ 1.0M: **Health & Beauty (R\$ 1,441.2K; 9.10%)**, **Watches & Gifts (R\$ 1,305.5K; 8.24%)**, **Bed Bath Table (R\$ 1,241.7K; 7.84%)**, **Sports & Leisure (R\$ 1,156.7K; 7.30%)**, and **Computers & Accessories (R\$ 1,059.3K; 6.69%)**.
- **Business Implication:** Because #1 Health & Beauty (`9,670` items) and #3 Bed Bath Table (`11,115` items) are naturally replenishable household/personal goods, they are ideal anchor verticals for automated Day-30 reorder incentives.

### Finding F-06 — Installment Financing Multiplies Average Payment Ticket by 3.7x at 10 Months
- **Metric & Scope:** Payment transaction volume and mean settlement value by `payment_installments` (`order_payments`, `103,886` rows; `103,543` across `1–10` months; overall mean `2.85` installments).
- **Evidence:** While single-month settlements dominate transaction count (**52,546 payment transactions** averaging **R\$ 112.42**), extended credit financing scales basket values monotonically: **8-month plans (`4,268` txns)** average **R\$ 307.74**, and **10-month plans (`5,328` payment transactions)** reach **R\$ 415.09 — 3.7x larger** than 1-month checkouts, enabling Credit Cards to capture **78.34% (R\$ 12.54M)** of payment value (`73.92%` of transactions).
- **Business Implication:** Installment duration is Olist's strongest AOV expansion mechanism; surfacing interest-free 6–10 month installment badges on carts above R\$ 200 directly encourages premium SKU upsells.

### Finding F-07 — Late Deliveries Trigger a -1.72 Star Satisfaction Collapse
- **Metric & Scope:** Average `review_score` segmented by `Delivery Status` across `96,476` delivered orders (`order_reviews` joined to `orders`).
- **Evidence:** On-time deliveries (`88,649` orders; `91.89%` exact timestamp SLA / `~93%` calendar-day `DATEDIFF`) earn **4.29 ★**, whereas delayed deliveries (`7,827` orders; `8.11%`) plunge to **2.57 ★** (`-1.72 ★` penalty). Delays concentrate heavily in the **North (22.59 days)** and **Northeast (20.01 days; 85.7% on-time)** versus the **Southeast (10.75 days; 92.6% on-time)** against a national mean of **12.56 days** (`12.50d` calendar-day) and **14.21%** freight share.
- **Business Implication:** Logistics SLA failure—not merchandise quality—drives detractors; cutting North/Northeast transit below 14 days via regional 3PL cross-docking directly protects marketplace trust.

### Finding F-08 — Post-Crisis Logistics Overhaul Cut Delivery Lead Times by 54% Between Mar and Aug 2018
- **Metric & Scope:** 20-month longitudinal trajectory of monthly average delivery days and on-time SLA rate (Jan 2017 – Aug 2018).
- **Evidence:** Two carrier stress events hit Olist: **Nov 2017 Black Friday (15.16 days; 85.69% on-time)** and the **Feb–Mar 2018 postal bottleneck**, where lead times peaked at **16.95 days** (Feb) and on-time SLA hit a trough of **78.64%** (Mar). Subsequent carrier optimization reduced average delivery speed by **54% down to 7.73 days in Aug 2018**, achieving a **98.64% on-time SLA peak in Jun 2018**.
- **Business Implication:** The Q2–Q3 2018 turnaround proves sub-9-day national fulfillment is achievable under normal load, but pre-contracted surge carrier capacity is essential before November peak volume.

### Finding F-09 — Extreme Right-Skewness (Skew = 7.69) & Bulk B2B Orders Pull Mean Item Value +52% Above Median
- **Metric & Scope:** Parametric and non-parametric descriptive statistics across `N = 112,650` line items (`order_items_analys` & `Top 20 Sells`).
- **Evidence:** Line-item `total_price` exhibits heavy right-skewness (**Skewness = 7.69**, **Kurtosis = 115.01**, **Std Dev = R\$ 190.72**), pulling the mean (**R\$ 140.64**) **+52.34% above the median (R\$ 92.32; IQR = R\$ 102.72)** across **8,253 (7.33%)** upper outliers—led by `#1` Order `03caa2...` (RJ, `8` items, **R\$ 13,664.08**) and a Top 20 mean of **R\$ 5,382.99**. Freight (`Mean R\$ 19.99`, `Median R\$ 16.26`) contains **12,134 (10.77%)** total IQR outliers (**11,613 / 10.31% upper** heavy-cargo shipments + **521 / 0.46% lower** zero-freight promos).
- **Business Implication:** Reporting mean ticket values alone overstates typical consumer spending; executive KPI tracking should pair parametric AOV (`R\$ 159.33`) with median basket benchmarks (`R\$ 92.32`/item) and dedicated B2B bulk-order tiers.

### Finding F-10 — 77.64% of Customer Purchases Occur Between Midday and Early Morning (12:00–05:59), Peaking in Afternoon Velocity
- **Metric & Scope:** Customer checkout dayparting on `orders.order_purchase_timestamp` (`N = 99,441` orders), governed separately from seller `shipping_limit_date`.
- **Evidence:** Exactly **77,201 orders (77.64%)** are placed between midday and early morning (`12:00–05:59`): **Evening & Night (`18:00–05:59`, 12 hrs)** captures the largest volume at **38,840 orders (39.06%; ~3,237/hr)**, closely trailed by **Afternoon (`12:00–17:59`, 6 hrs)** at **38,361 orders (38.58%)**, which delivers the **highest hourly checkout intensity (~6,394 orders/hr — 1.98x evening density)**, while **Morning (`06:00–11:59`)** accounts for **22,240 (22.36%; ~3,707/hr)**.
- **Business Implication:** Concentrating CRM push notifications, paid retargeting bids, and flash-sale launches into the `12:00–22:00` high-velocity window maximizes conversion efficiency per marketing real spent.

### Finding F-11 — Boleto Sustains 17.92% Cash-Inclusive Revenue (100% Single-Tender), While 79.3% of Vouchers Act as Split Credits
- **Metric & Scope:** Multi-tender payment sequence decomposition (`payment_sequential` / `Seq`) across `103,886` `order_payments` transactions.
- **Evidence:** Overall, **92.87% (`96,479` rows)** settle via a Single Payment and **7.13% (`7,407` rows)** via Split Payments. **Boleto (Bank Slip)** generates **R\$ 2,869,361.27 (17.92% value; 19,784 txns / 19.04%)** at **100% single-tender**, serving unbanked and credit-averse shoppers (including 6 of the Top 20 highest-value orders), whereas **79.3% of Voucher transactions (`4,581` of `5,775`)** occur as split-tender checkouts paired with Credit Cards.
- **Business Implication:** Checkout UX must preserve frictionless one-click `Voucher + Credit Card` split settlement for loyalty coupons while adding instant confirmation rails alongside Boleto to accelerate cash-slip dispatch.

## Five Quantified Strategic Recommendations (Section 8)

| Action | Evidence | Owner & Timeline | Target KPI | Risk & Mitigation |
| :--- | :--- | :--- | :--- | :--- |
| R-01. Launch Day-30 Post-Delivery Replenishment & Voucher Loop | 96.88% one-time buyers (3.12% repeat); Health & Beauty (#1, R\$ 1.44M) & Bed Bath Table (#3, R\$ 1.24M); 79.3% Voucher+Card split usage. | CRM & Retention Lead | Q1–Q2 (60 Days) | Lift Repeat Rate 3.12% -> 6.0%+ (+R\$ 478K+ organic gross revenue). | Margin dilution from excessive coupons -> Gate R\$ 20 split-vouchers to >=R\$ 120 carts on >=4 ★ delivered orders. |
| R-02. Deploy North/Northeast 3PL Hubs & Regional Seller Onboarding | North (22.59d; 0.16% sellers) & NE (20.01d; 85.7% SLA; 1.81% sellers) vs. SE (10.75d; 73.89% sellers); -1.72 ★ late rating collapse. | Logistics & Marketplace Supply | Q2–Q4 (6 Months) | Cut North/NE lead time < 14.0 days; lift NE on-time SLA 85.7% -> >=93.0%. | Fixed 3PL warehouse underutilization -> Start with asset-light cross-dock partners in Salvador (BA) & Recife (PE) for Top 500 SKUs. |
| R-03. Promote 6–10 Month Financing Badges on R\$ 200+ Carts & Instant Slip Rails | 10-mo avg payment R\$ 415.09 (3.7x 1-mo R\$ 112.42); Credit Card 78.34% value; Boleto 17.92% value (6 of Top 20 B2B orders). | Payments & Checkout PM | Q1 (45 Days) | Expand all-order AOV R\$ 159.33 -> R\$ 180.00+ (+13% basket lift). | Installment MDR/chargeback cost -> Co-fund 6–10 mo interest-free tiers with high-margin Watch/Tech sellers & add instant Pix/Boleto alerts. |
| R-04. Daypart Promo Pushes & Retargeting Bids to 12:00–22:00 Window | 77.64% (77,201) of orders occur 12:00–05:59; Afternoon peaks at ~6,394 orders/hr (38.58%) + Evening/Night 39.06% vs. Morning 22.36%. | Performance Marketing | Immediate (14 Days) | +10–15% promo conversion rate & -12% wasted morning ad spend. | Ad auction CPC inflation during prime hours -> Trigger automated CRM push/email at 12:15 & 19:00 before paid social bid multipliers. |
| R-05. Lock Pre-Peak Carrier Surge SLAs & Automated Low-Stock Buffers | Nov 2017 Black Friday dip (85.69% SLA), Mar 2018 crisis (78.64% SLA / 16.95d), and 609 Unavailable + 625 Canceled orders (R\$ 165.3K gap). | Supply Chain & Ops | 30 Days Pre-Q4/Q1 | Sustain >=95.0% On-Time SLA, >=4.25 ★ reviews, & <0.30% stockout rate. | Seller inventory sync lag -> Enforce automated SKU pause at <=2 units and diversify regional backup carriers 30 days pre-Black Friday. |

## Consolidated AI Usage Disclosure (Section 9.3)

| Stage | AI Tool | Prompt / Task | Human Verification |
| :--- | :--- | :--- | :--- |
| **1. Relational Schema & ERD** | Google Gemini | Generate DBML table definitions and PK/FK cardinalities across all 9 Olist CSV structures for dbdiagram.io. | Validated all 9 PK/FK keys against PostgreSQL create_tables.sql; enforced VARCHAR(5) on postal prefixes. |
| **2. Python & OpenRefine Cleaning** | Google Gemini | Draft Unicode NFKD accent-stripping scripts, Brazil GPS bounding-box filter, and OpenRefine GREL IBGE/imputation formulas. | Executed interactive Key Collision clustering (611 -> 574 seller cities), verified 0 'Other' regions, and reconciled Row Bridge. |
| **3. Excel Power Query M-Code** | Google Gemini | Author case-insensitive status_group M-expression using Text.Lower and List.Contains plus Boleto localization rule. | Applied 12-step ETL in Excel Power Query, preserved 4,908 valid null delivery dates, and verified 97.02% Completed share. |
| **4. Excel Statistical Formulas** | Google Gemini | Review nested 3-table XLOOKUP, dynamic IQR outlier fences (QUARTILE.INC + COUNTIF), and dayparting IF/AND/HOUR logic. | Built order_items_analys, Top 20 Sells (#1 R$ 13,664.08), and separated seller shipping_limit_date from purchase timestamps. |
| **5. Power BI DAX Engineering** | Google Gemini | Diagnose customer_unique_id retention DAX, CONTAINSSTRING Credit Card Share, Delivery SLA measures, and like-for-like YoY DAX. | Verified every DAX output against PostgreSQL/Excel ground truth (3.12% repeat, 78.34% card share, +139.42% Jan–Aug YoY). |
| **6. Interactive HTML Slide Deck** | Google Gemini | Structure 20-slide Reveal.js defense deck with 14 minimalist SVG charts and 27-state interactive Brazil choropleth. | Audited data grains (52,546 payment transactions), chronological time-of-day bars, and 0 layout overflows for oral defense. |
| **7. Technical Report Automation** | Google Gemini | Structure python-docx formatting helpers, monochrome-blue matplotlib figures, and cross-artifact reconciliation tables. | Independently verified 100% of figures, formulas, and findings to ensure full oral explainability under Syllabus Section 7. |

"""
Programmatically builds the complete 15-16 page submission-ready technical report:
  - Project_Documentation_Final.docx (and Project_Documentation.docx)
  - PROJECT_DOCUMENTATION.md
  - High-DPI (220 DPI) monochrome-blue analytical figures in figures/

Author: Otabek Haydarov (Group 25-301 DA) | Instructor: Lochinbek Uzoqov
Topic #2: E-Commerce Customer Behavior Analytics (Brazilian Olist Dataset, 2016-2018)
"""

from __future__ import annotations

import argparse
import shutil
from pathlib import Path

import docx
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


WORKSPACE_DIR = Path(r"G:\My Drive\Data Analitics\Projects\Kaggle\brazilian-ecommerce")
NEW_FOLDER_DIR = Path(r"G:\My Drive\Data Analitics\Projects\Kaggle\New folder")
FIG_DIR = WORKSPACE_DIR / "figures"
ERD_PATH = WORKSPACE_DIR / "erd.png"

OUT_DOCX_PRIMARY = WORKSPACE_DIR / "Project_Documentation_Final.docx"
OUT_DOCX_ALIAS = WORKSPACE_DIR / "Project_Documentation.docx"
OUT_MD_PRIMARY = WORKSPACE_DIR / "PROJECT_DOCUMENTATION.md"

SYNC_DOCX_TARGETS = [
    NEW_FOLDER_DIR / "Project_Documentation_Final.docx",
    NEW_FOLDER_DIR / "Project_Documentation.docx",
]
SYNC_MD_TARGET = NEW_FOLDER_DIR / "Project_Documentation.md"

# Executive Monochrome-Blue Palette
HEX_NAVY = "1E3A8A"
HEX_DARK = "0F172A"
HEX_ACCENT = "118DFF"
HEX_BLUE = "3B82F6"
HEX_LIGHT_BLUE = "93C5FD"
HEX_PALE_BLUE = "EFF6FF"
HEX_CRIMSON = "E11D48"
HEX_SLATE = "475569"
HEX_ZEBRA = "F8FAFC"
HEX_BORDER = "CBD5E1"

RGB_NAVY = RGBColor(0x1E, 0x3A, 0x8A)
RGB_DARK = RGBColor(0x0F, 0x17, 0x2A)
RGB_BODY = RGBColor(0x1F, 0x29, 0x37)
RGB_ACCENT = RGBColor(0x1E, 0x40, 0xAF)
RGB_SLATE = RGBColor(0x47, 0x55, 0x69)
RGB_MUTED = RGBColor(0x64, 0x74, 0x8B)
RGB_WHITE = RGBColor(0xFF, 0xFF, 0xFF)
RGB_CRIMSON = RGBColor(0xBE, 0x12, 0x3C)


# ==============================================================================
# 1. HIGH-DPI FIGURE GENERATION (220 DPI, MONOCHROME-BLUE PALETTE)
# ==============================================================================

def style_axes(ax) -> None:
    ax.set_facecolor("#FFFFFF")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color("#CBD5E1")
    ax.spines["bottom"].set_color("#CBD5E1")
    ax.tick_params(colors="#334155", labelsize=8.5)


def generate_figures() -> dict[str, Path]:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    plt.rcParams["font.sans-serif"] = ["Segoe UI", "Calibri", "DejaVu Sans"]
    plt.rcParams["axes.edgecolor"] = "#CBD5E1"
    plt.rcParams["text.parse_math"] = False

    # ------------------------------------------------------------------
    # Figure 2: Excel Behavioral Analysis (Time of Day + Single vs Split)
    # ------------------------------------------------------------------
    fig2_path = FIG_DIR / "fig2_excel_behavioral.png"
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.6, 3.45), dpi=220)
    fig.patch.set_facecolor("#FFFFFF")

    periods = ["Morning\n(06:00–11:59)", "Afternoon\n(12:00–17:59)", "Evening & Night\n(18:00–05:59)"]
    counts = [22240, 38361, 38840]
    shares = [22.36, 38.58, 39.06]
    colors1 = ["#CBD5E1", "#3B82F6", "#1E3A8A"]
    style_axes(ax1)
    ax1.grid(axis="y", color="#F1F5F9", linewidth=0.8, zorder=0)
    bars = ax1.bar(periods, counts, color=colors1, width=0.52, zorder=3, edgecolor="none")
    ax1.set_ylim(0, 46500)
    ax1.set_ylabel("Orders (N = 99,441)", fontsize=8.5, color="#334155", fontweight="bold")
    ax1.set_title("A. Order Volume by Purchase Time of Day", fontsize=9.8, fontweight="bold", color="#0F172A", pad=8)
    ax1.yaxis.set_major_formatter(lambda x, _: f"{int(x/1000)}K")
    for b, c, s in zip(bars, counts, shares):
        ax1.text(
            b.get_x() + b.get_width() / 2,
            c + 1050,
            f"{c:,}\n({s:.2f}%)",
            ha="center",
            va="bottom",
            fontsize=8.0,
            fontweight="bold",
            color="#0F172A",
        )

    channels = ["Debit Card", "Voucher", "Boleto (Bank Slip)", "Credit Card"]
    single_vals = np.array([1526, 1194, 19784, 73972])
    split_vals = np.array([3, 4581, 0, 2823])
    notes2 = ["1,529 (0.2% split)", "5,775 (79.3% split!)", "19,784 (100% single)", "76,795 (3.7% split)"]
    y_pos = np.arange(len(channels))
    style_axes(ax2)
    ax2.grid(axis="x", color="#F1F5F9", linewidth=0.8, zorder=0)
    ax2.barh(y_pos, single_vals, height=0.52, color="#1E3A8A", label="Single (92.87%)", zorder=3)
    ax2.barh(y_pos, split_vals, left=single_vals, height=0.52, color="#E11D48", label="Split (7.13%)", zorder=3)
    ax2.set_yticks(y_pos)
    ax2.set_yticklabels(channels, fontsize=8.5, fontweight="bold", color="#1E293B")
    ax2.set_xlim(0, 102000)
    ax2.xaxis.set_major_formatter(lambda x, _: f"{int(x/1000)}K")
    ax2.set_xlabel("Payment Transactions (N = 103,886)", fontsize=8.5, color="#334155", fontweight="bold")
    ax2.set_title("B. Single vs. Split Payments by Channel", fontsize=9.8, fontweight="bold", color="#0F172A", pad=8)
    ax2.legend(loc="lower right", frameon=True, facecolor="#FFFFFF", edgecolor="#E2E8F0", fontsize=7.8)
    for idx, (tot, lbl) in enumerate(zip(single_vals + split_vals, notes2)):
        txt_col = "#BE123C" if "79.3%" in lbl else "#334155"
        ax2.text(tot + 1200, idx, lbl, va="center", ha="left", fontsize=7.8, fontweight="bold", color=txt_col)

    fig.tight_layout(pad=1.2)
    fig.savefig(fig2_path, dpi=220)
    plt.close(fig)

    # ------------------------------------------------------------------
    # Figure 3: Power BI Pages 1 & 2 (Monthly Revenue + Top 10 States)
    # ------------------------------------------------------------------
    fig3_path = FIG_DIR / "fig3_pbi_pages1_2.png"
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.6, 3.55), dpi=220)
    fig.patch.set_facecolor("#FFFFFF")

    months = [
        "Jan17", "Feb17", "Mar17", "Apr17", "May17", "Jun17", "Jul17", "Aug17", "Sep17", "Oct17",
        "Nov17", "Dec17", "Jan18", "Feb18", "Mar18", "Apr18", "May18", "Jun18", "Jul18", "Aug18",
    ]
    rev_k = [
        137.19, 286.28, 432.05, 412.42, 586.19, 502.96, 584.97, 668.20, 720.40, 769.31,
        1179.14, 863.55, 1107.30, 986.91, 1155.13, 1159.70, 1149.78, 1022.68, 1058.73, 1003.31,
    ]
    x_idx = np.arange(len(months))
    style_axes(ax1)
    ax1.grid(axis="y", color="#F1F5F9", linewidth=0.8, zorder=0)
    ax1.fill_between(x_idx, rev_k, color="#EFF6FF", alpha=0.85, zorder=2)
    ax1.plot(x_idx, rev_k, color="#1E3A8A", linewidth=2.0, marker="o", markersize=3.5, zorder=3)
    ax1.scatter([10], [1179.14], color="#E11D48", s=34, zorder=4)
    ax1.annotate(
        "Nov 2017 Peak:\nR$ 1,179.1K (8.6x)",
        xy=(10, 1179.14),
        xytext=(2.4, 1085),
        fontsize=7.8,
        fontweight="bold",
        color="#1E3A8A",
        arrowprops=dict(arrowstyle="->", color="#1E3A8A", lw=0.9),
    )
    ax1.text(
        0.47,
        0.10,
        "Jan–Aug YoY: +139.42%\n(R$ 8.64M vs. R$ 3.61M)",
        transform=ax1.transAxes,
        fontsize=7.7,
        fontweight="bold",
        color="#0F172A",
        bbox=dict(boxstyle="round,pad=0.35", facecolor="#F8FAFC", edgecolor="#CBD5E1"),
    )
    ax1.set_ylim(0, 1340)
    xt_pos = [0, 3, 6, 9, 12, 15, 19]
    ax1.set_xticks(xt_pos)
    ax1.set_xticklabels([months[i] for i in xt_pos], fontsize=7.8)
    ax1.yaxis.set_major_formatter(lambda x, _: f"R${int(x)}K")
    ax1.set_title("A. Page 1 — Monthly Gross Revenue (2017–2018)", fontsize=9.8, fontweight="bold", color="#0F172A", pad=8)

    states = ["ES", "GO", "DF", "SC", "BA", "PR", "RS", "MG", "RJ", "SP"]
    st_rev = [0.325, 0.348, 0.353, 0.610, 0.612, 0.801, 0.886, 1.856, 2.130, 5.922]
    st_pct = [2.05, 2.19, 2.23, 3.85, 3.86, 5.06, 5.59, 11.72, 13.44, 37.38]
    st_cols = ["#CBD5E1"] * 3 + ["#93C5FD"] * 2 + ["#60A5FA"] * 2 + ["#3B82F6"] * 2 + ["#1E3A8A"]
    style_axes(ax2)
    ax2.grid(axis="x", color="#F1F5F9", linewidth=0.8, zorder=0)
    y_st = np.arange(len(states))
    ax2.barh(y_st, st_rev, color=st_cols, height=0.62, zorder=3)
    ax2.set_yticks(y_st)
    ax2.set_yticklabels(states, fontsize=8.2, fontweight="bold", color="#1E293B")
    ax2.set_xlim(0, 7.55)
    ax2.xaxis.set_major_formatter(lambda x, _: f"R${x:.0f}M")
    ax2.set_title("B. Page 2 — Top 10 States (Top 3 = 62.54% of Brazil)", fontsize=9.8, fontweight="bold", color="#0F172A", pad=8)
    for idx, (rv, pc) in enumerate(zip(st_rev, st_pct)):
        ax2.text(rv + 0.09, idx, f"R${rv:.2f}M ({pc:.1f}%)", va="center", fontsize=7.5, fontweight="bold", color="#0F172A")

    fig.tight_layout(pad=1.2)
    fig.savefig(fig3_path, dpi=220)
    plt.close(fig)

    # ------------------------------------------------------------------
    # Figure 4: Power BI Pages 3 & 4 (Installments + Regional Logistics)
    # ------------------------------------------------------------------
    fig4_path = FIG_DIR / "fig4_pbi_pages3_4.png"
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.6, 3.55), dpi=220)
    fig.patch.set_facecolor("#FFFFFF")

    inst_m = np.arange(1, 11)
    inst_txns = [52546, 12413, 10461, 7098, 5239, 3920, 1626, 4268, 644, 5328]
    inst_avg = [112.42, 127.23, 142.54, 163.98, 183.47, 209.85, 187.67, 307.74, 203.44, 415.09]
    style_axes(ax1)
    ax1.grid(axis="y", color="#F1F5F9", linewidth=0.8, zorder=0)
    ax1.bar(inst_m, inst_txns, color="#93C5FD", width=0.55, label="Payment Txns", zorder=2)
    ax1.set_ylim(0, 60000)
    ax1.set_xticks(inst_m)
    ax1.set_xlabel("Installments (Months)", fontsize=8.3, fontweight="bold", color="#334155")
    ax1.set_ylabel("Payment Transactions", fontsize=8.3, fontweight="bold", color="#334155")
    ax1.yaxis.set_major_formatter(lambda x, _: f"{int(x/1000)}K")

    ax1b = ax1.twinx()
    ax1b.spines["top"].set_visible(False)
    ax1b.spines["left"].set_visible(False)
    ax1b.spines["right"].set_color("#CBD5E1")
    ax1b.plot(inst_m, inst_avg, color="#1E3A8A", linewidth=2.1, marker="o", markersize=4.0, label="Avg Payment (R$)", zorder=4)
    ax1b.set_ylim(0, 480)
    ax1b.tick_params(colors="#1E3A8A", labelsize=8.2)
    ax1b.yaxis.set_major_formatter(lambda x, _: f"R${int(x)}")
    ax1b.annotate(
        "10 mo: R$ 415.09\n(3.7x vs 1-mo R$ 112.42)",
        xy=(10, 415.09),
        xytext=(3.9, 395),
        fontsize=7.7,
        fontweight="bold",
        color="#1E3A8A",
        arrowprops=dict(arrowstyle="->", color="#1E3A8A", lw=0.9),
    )
    ax1.set_title("A. Page 3 — Payment Txns & Avg Ticket by Installments", fontsize=9.6, fontweight="bold", color="#0F172A", pad=8)

    regs = ["Southeast", "South", "Central-West", "Northeast", "North"]
    reg_days = [10.75, 14.03, 15.02, 20.01, 22.59]
    reg_sla = [92.6, 93.0, 92.0, 85.7, 90.2]
    reg_cols = ["#1E3A8A", "#60A5FA", "#60A5FA", "#E11D48", "#E11D48"]
    style_axes(ax2)
    ax2.grid(axis="x", color="#F1F5F9", linewidth=0.8, zorder=0)
    y_rg = np.arange(len(regs))
    ax2.barh(y_rg, reg_days, color=reg_cols, height=0.54, zorder=3)
    ax2.set_yticks(y_rg)
    ax2.set_yticklabels(regs, fontsize=8.4, fontweight="bold", color="#1E293B")
    ax2.set_xlim(0, 33.0)
    ax2.set_ylim(-1.85, 4.58)
    ax2.set_xlabel("Avg Delivery Lead Time (Days, N = 96,476)", fontsize=8.3, fontweight="bold", color="#334155")
    ax2.set_title("B. Page 4 — Regional Lead Time & Late-Delivery Penalty", fontsize=9.6, fontweight="bold", color="#0F172A", pad=8)
    for idx, (d_val, sla) in enumerate(zip(reg_days, reg_sla)):
        c_txt = "#BE123C" if d_val >= 20 else "#0F172A"
        ax2.text(d_val + 0.4, idx, f"{d_val:.2f}d ({sla:.1f}% SLA)", va="center", fontsize=7.7, fontweight="bold", color=c_txt)
    ax2.text(
        0.51,
        0.122,
        "SLA Review Penalty: On-Time (91.89%) = 4.29/5.0  vs.  Delayed (8.11%) = 2.57/5.0\n"
        "Late deliveries trigger a -1.72 star rating drop across 7,827 delayed orders",
        transform=ax2.transAxes,
        ha="center",
        va="center",
        fontsize=6.65,
        fontweight="bold",
        color="#BE123C",
        linespacing=1.42,
        bbox=dict(boxstyle="round,pad=0.92,rounding_size=0.35", facecolor="#FFF1F2", edgecolor="#FDA4AF", linewidth=1.0),
    )

    fig.tight_layout(pad=1.2)
    fig.savefig(fig4_path, dpi=220)
    plt.close(fig)

    return {
        "fig1_erd": ERD_PATH,
        "fig2_excel": fig2_path,
        "fig3_pbi12": fig3_path,
        "fig4_pbi34": fig4_path,
    }


# ==============================================================================
# 2. VERIFIED GROUND-TRUTH DATA TABLES & CODE BLOCKS
# ==============================================================================

EXEC_KPI_ROWS = [
    ["Gross Itemized Revenue", "order_items (112,650 items)", "R$ 15,843,553.24", "R$ 13,591,643.70 product + R$ 2,251,909.54 freight (98,666 orders)"],
    ["Checkout Payment Value", "order_payments (103,886 txns)", "R$ 16,008,872.12", "99,440 paid orders; R$ 165,318.88 (1.03%) gap on 775 canceled/unavail."],
    ["Order Volume & Fulfillment", "orders (99,441 headers)", "97.02% Completed", "96,478 Completed | 1,729 In Progress (1.74%) | 1,234 Failed (1.24%)"],
    ["Average Order Value (AOV)", "All vs. Itemized Orders", "R$ 159.33 / R$ 160.58", "R$ 159.33 across all 99,441 orders; R$ 160.58 across 98,666 itemized"],
    ["Like-for-Like YoY Growth", "Jan–Aug 2018 vs. Jan–Aug 2017", "+139.42%", "R$ 8,643,531.14 vs. R$ 3,610,270.15; Nov 2017 peak R$ 1,179,144 (8.6x)"],
    ["Unique Buyers & Retention", "customers (customer_unique_id)", "96,096 | 3.12% Repeat", "2,997 repeat buyers (3,345 orders) vs. 93,099 one-time (96.88%); CLV R$ 164.87"],
    ["Payment & Financing Lever", "order_payments (avg 2.85 mo)", "78.34% Credit Card", "Boleto 17.92%; 10-mo avg R$ 415.09 (5,328 txns) = 3.7x 1-mo R$ 112.42 (52,546)"],
    ["Delivery SLA & Sentiment", "96,476 delivered | 99,224 rev.", "12.56d | 91.89% SLA", "Overall 4.09 ★; On-Time 4.29 ★ (88,649) vs. Delayed 2.57 ★ (7,827; -1.72 ★)"],
]

ROADMAP_ROWS = [
    ["1. Data Quality & Cleaning", "PostgreSQL, Python, OpenRefine", "Audit & resolve 5 issue classes across 9 CSVs (1,550,922 raw rows) with dual-DB backup and full Row Bridge reconciliation.", "12 pts"],
    ["2. Excel Statistical Analysis", "Microsoft Excel (Tables, Formulas)", "Compute 15+ descriptive & IQR outlier stats (N=112,650), 7 formula combinations (XLOOKUP, SUMIF, COUNTIF, IFS), Top 20 orders, 3+ PivotTables.", "24 pts"],
    ["3. Power Query ETL & Model", "Excel Power Query & Power Pivot", "Execute 12 documented Applied Steps on orders; localize Boleto (Bank Slip); build 4-table (415,418-row) xVelocity *:1 Data Model.", "12 pts"],
    ["4. Star Schema, DAX & BI", "Power BI Desktop (PostgreSQL)", "Model 9 tables + Dim_Calendar + _Measures; verify 12+ DAX measures across 4 pages (Executive Summary, Customer Segment, Product & Payment, Logistics & Delivery).", "24 pts"],
    ["5. Findings & Oral Defense", "Word (.docx/.pdf), Reveal.js HTML", "Deliver 11 evidence-backed findings, 5 quantified recommendations, AI disclosure table, and 20-slide interactive defense deck.", "28 pts"],
]

TABLE_INVENTORY_ROWS = [
    ["olist_orders_dataset.csv", "Core Fact", "1 row per order header (order_id)", "99,441", "8", "4,908", "0"],
    ["olist_order_items_dataset.csv", "Line-Item Fact", "1 row per purchased item (order_id, order_item_id)", "112,650", "7", "0", "0"],
    ["olist_order_payments_dataset.csv", "Payment Fact", "1 row per payment transaction (order_id, payment_sequential)", "103,886", "5", "0", "0"],
    ["olist_customers_dataset.csv", "Customer Dim", "1 row per order customer key (customer_id; buyer: customer_unique_id)", "99,441", "5", "0", "0"],
    ["olist_order_reviews_dataset.csv", "Review Fact/Dim", "1 row per review record (review_id, order_id)", "99,224", "7", "145,903", "0"],
    ["olist_products_dataset.csv", "Product Dim", "1 row per catalog SKU (product_id)", "32,951", "9", "2,448", "0"],
    ["olist_sellers_dataset.csv", "Seller Dim", "1 row per merchant (seller_id)", "3,095", "4", "0", "0"],
    ["olist_geolocation_dataset.csv", "Spatial Lookup", "1 row per GPS sample (geolocation_zip_code_prefix)", "1,000,163", "5", "0", "279,680*"],
    ["product_category_name_translation.csv", "Category Lookup", "1 row per PT-to-EN category mapping (product_category_name)", "71", "2", "0", "0"],
]

DQ_ISSUES_ROWS = [
    ["1", "Duplicate & Out-of-Bounds GPS", "olist_geolocation_dataset", "42 non-Brazil GPS + 279,680 duplicates", "Filter Brazil bounding box; deduplicate to 720,441 rows & 19,011 ZIP centroids."],
    ["2", "Unpopulated Review Text", "olist_order_reviews_dataset", "145,903 blanks (87,656 titles + 58,247 msgs)", "Preserve all 99,224 numerical scores; impute blank text to 'No Review' via GREL."],
    ["3", "Diacritics, Leading-Zero ZIPs & Typos", "customers, sellers, geolocation", "24.13% cust / 33.18% seller '0'-ZIPs; 611 seller cities", "Enforce VARCHAR(5) / .zfill(5), strip NFKD accents, cluster seller cities 611 -> 574."],
    ["4", "Lifecycle Null Delivery Dates", "olist_orders_dataset", "4,908 nulls across 3 lifecycle timestamps", "Retain valid nulls on 2,963 non-delivered orders so delivery KPIs stay unbiased."],
    ["5", "Missing Product Category & Metadata", "olist_products_dataset", "2,448 nulls (610 blank categories + dimensions)", "Impute blank categories to 'other' (saving 1,604 items), zero-fill dims, add 72nd lookup."],
]

METRICS_ROWS = [
    ["Total Gross Revenue", "Financial", "SUM(order_items[price] + order_items[freight_value]) = R$ 15,843,553.24 (itemized) vs. SUM(order_payments[payment_value]) = R$ 16,008,872.12."],
    ["Product Revenue", "Financial", "SUM(order_items[price]) = R$ 13,591,643.70 net merchandise revenue excluding R$ 2,251,909.54 shipping freight."],
    ["Average Order Value (AOV)", "Financial", "Gross Itemized Revenue / All Orders (99,441) = R$ 159.33; across 98,666 itemized orders = R$ 160.58."],
    ["Freight Share %", "Financial", "SUM(order_items[freight_value]) / Total Gross Revenue = R$ 2,251,909.54 / R$ 15,843,553.24 = 14.21% (mean R$ 19.99/item)."],
    ["Like-for-Like YoY Growth %", "Financial", "(Rev Jan–Aug 2018 - Rev Jan–Aug 2017) / Rev Jan–Aug 2017 = (8,643,531.14 - 3,610,270.15) / 3,610,270.15 = +139.42%."],
    ["Repeat Customer Rate %", "Behavioral", "Unique buyers (customer_unique_id) with >1 distinct order_id (2,997) / Total unique buyers (96,096) = 3.12%."],
    ["Customer Lifetime Value (CLV)", "Behavioral", "Total Gross Revenue (R$ 15,843,553.24) / DISTINCTCOUNT(customers[customer_unique_id]) (96,096) = R$ 164.87."],
    ["Average Review Score", "Behavioral", "AVERAGE(order_reviews[review_score]) across 99,224 submitted ratings on a 1–5 star scale = 4.09 ★."],
    ["Avg Delivery Days", "Logistics", "AVERAGE(order_delivered_customer_date - order_purchase_timestamp) across 96,476 delivered orders = 12.56d (DATEDIFF DAY: 12.50d)."],
    ["On-Time Delivery Rate %", "Logistics", "Delivered orders arriving <= order_estimated_delivery_date (88,649) / 96,476 delivered orders = 91.89% (calendar-day: ~93%)."],
]

GOVERNANCE_ROWS = [
    ["Immutable Raw Archive", "data/*.csv & dataset .zip", "Read-Only Source: Original 9 Kaggle CSV files retained completely untouched on disk.", "9 CSVs (1,550,922 rows)"],
    ["Cold PostgreSQL Backup", "brazilian_ecommerce_backup", "Immutable Clone: Byte-level pg_dump / pg_restore baseline created prior to ETL.", "9 tables (1,550,922 rows)"],
    ["Operational ETL Database", "brazilian_ecommerce (PG 5432)", "Active Analytical Store: Schema-enforced relational store feeding Python & Power BI.", "9 cleaned tables + lookups"],
]

CUSTOMERS_CLEAN_ROWS = [
    ["Postal Prefix (customer_zip_code_prefix)", "PostgreSQL / Python", "Enforced VARCHAR(5) & .str.strip().str.zfill(5) to protect leading zeros in São Paulo (01xxx–09xxx).", "23,991 rows (24.13%) leading '0' saved"],
    ["City Normalization (customer_city)", "01_clean_customer_cities.py", "Unicode NFKD accent removal to ASCII, whitespace collapse, and Title Case standardization.", "99,441 rows (4,119 cities; 0 lost)"],
    ["Macro-Region Enrichment", "02_enrich_states_and_regions.py", "Mapped all 27 Brazilian UF state codes to full ASCII state names and 5 official IBGE macro-regions.", "customer_state_name & customer_region"],
    ["Identity & Join Key Governance", "Power Pivot & Power BI", "customer_id (99,441) joins 1:1/*:1 to orders; customer_unique_id (96,096) isolates true buyer retention.", "96,096 unique buyers verified"],
]

GREL_REGION_CODE = (
    'if(["SP", "RJ", "MG", "ES"].contains(value.toUppercase().trim()), "Southeast",\n'
    '  if(["PR", "SC", "RS"].contains(value.toUppercase().trim()), "South",\n'
    '    if(["BA", "PE", "CE", "MA", "PB", "RN", "AL", "SE", "PI"].contains(value.toUppercase().trim()), "Northeast",\n'
    '      if(["DF", "GO", "MT", "MS"].contains(value.toUppercase().trim()), "Central-West",\n'
    '        if(["AM", "PA", "RO", "TO", "AC", "AP", "RR"].contains(value.toUppercase().trim()), "North", "Other")))))'
)

IBGE_REGION_ROWS = [
    ["Southeast", "SP, RJ, MG, ES (4 states)", "68,266 (68.65%)", "2,287 (73.89%)", "R$ 10,232,324 (64.58%)"],
    ["South", "PR, SC, RS (3 states)", "14,148 (14.23%)", "668 (21.58%)", "R$ 2,296,976 (14.50%)"],
    ["Northeast", "BA, PE, CE, MA, PB, RN, AL, SE, PI (9)", "9,394 (9.45%)", "56 (1.81%)", "R$ 1,880,800 (11.87%)"],
    ["Central-West", "DF, GO, MT, MS (4 states)", "5,782 (5.81%)", "79 (2.55%)", "R$ 1,023,062 (6.46%)"],
    ["North", "AM, PA, RO, TO, AC, AP, RR (7 states)", "1,851 (1.86%)", "5 (0.16%)", "R$ 410,392 (2.59%)"],
    ["Total (Verified)", "All 27 Federative Units ('Other' = 0)", "99,441 (100.00%)", "3,095 (100.00%)", "R$ 15,843,553 (100.00%)"],
]

GEO_BRIDGE_ROWS = [
    ["Raw Geolocation Input", "1,000,163", "—", "Ingested olist_geolocation_dataset.csv (8,011 raw city text variants; enforced 5-digit .zfill(5) ZIPs)."],
    ["Brazil GPS Bounding-Box Filter", "1,000,121", "-42", "Purged 42 corrupt overseas/ocean GPS outliers outside Lat -33.75°..+5.27°, Lng -73.98°..-32.00°."],
    ["OpenRefine Clustering & Dedup", "720,441", "-279,680", "Normalized city names to ASCII Title Case and removed 279,680 post-normalization duplicate coordinate rows."],
    ["Canonical 1:1 ZIP Centroid Lookup", "19,011", "Aggregated", "Built geolocation_zip_lookup.csv (mean lat/lng centroid, mode city/state per ZIP) resolving M:N BI map joins."],
]

PRODUCTS_CLEAN_ROWS = [
    ["products.product_category_name", "32,951 rows", "610 -> 0", 'GREL & 05_clean_products.py: if(isBlank(value), "other", value.trim()); protects 1,604 order_items across 1,452 orders.'],
    ["products (name/desc length, photos_qty)", "32,951 rows", "1,830 -> 0", "GREL: if(isBlank(value), 0, value.toNumber()) — 610 missing cells per metadata column zero-filled."],
    ["products (weight_g, length/height/width_cm)", "32,951 rows", "8 -> 0", "GREL: if(isBlank(value), 0, value.toNumber()) — 2 missing physical dimension records zero-filled."],
    ["product_category_name_translation", "71 -> 72 rows", "0 -> 0", "Appended 72nd lookup key ('other' -> 'other / not specified') guaranteeing 100% English category coverage."],
]

GREL_PRODUCTS_REVIEWS_CODE = (
    '// OpenRefine GREL transforms on products (32,951 rows) and order_reviews (99,224 rows):\n'
    'if(isBlank(value), "other", value.trim())       // products.product_category_name (610 blanks -> "other")\n'
    'if(isBlank(value), 0, value.toNumber())         // products 7 numeric metadata & dimension fields (1,838 blanks -> 0)\n'
    'if(isBlank(value), "No Review", value.trim())   // order_reviews title (87,656) & message (58,247) after whitespace trim'
)

ROW_BRIDGE_ROWS = [
    ["customers", "99,441", "0", "99,441", "0", "Python (01, 02): .zfill(5) (24.13% '0'-ZIPs), NFKD Title Case, 5 IBGE regions"],
    ["sellers", "3,095", "0", "3,095", "0", "OpenRefine + Python (04): 33.18% '0'-ZIPs, clustered cities 611 -> 574, IBGE"],
    ["geolocation", "1,000,163", "-42 GPS / -279,680 dups", "720,441 (+19,011 ZIP)", "0", "OpenRefine + Python (03): Brazil bounding box & 19,011 1:1 ZIP centroids"],
    ["products", "32,951", "0", "32,951", "0", "OpenRefine + Python (05): 610 'other' categories, 1,838 numeric cells -> 0"],
    ["category_translation", "71", "+1 ('other' row)", "72", "0", "Lookup sync: appended 'other' -> 'other / not specified' (72 English labels)"],
    ["order_reviews", "99,224", "0", "99,224", "0", "OpenRefine + Python (06): 145,903 text blanks -> 'No Review'; scores intact"],
    ["order_payments", "103,886", "0", "103,886", "0", "Python (07) & Excel Power Query: Title Case, Boleto (Bank Slip), Seq column"],
    ["orders", "99,441", "0", "99,441", "4,908 (valid)", "Python (08) & Power Query (12 steps): status_group, purchase_time_of_day"],
    ["order_items", "112,650", "0", "112,650", "0", "Power Query & Excel Tables: total_price, shipping_date/time, NORM.DIST"],
]

PAYMENTS_PQ_ROWS = [
    ["credit_card -> Credit Card", "76,795 (73.92%)", "R$ 12,542,084.19 (78.34%)", "73,972 single / 2,823 split (3.7%)", "Primary installment & high-ticket checkout rail."],
    ["boleto -> Boleto (Bank Slip)", "19,784 (19.04%)", "R$ 2,869,361.27 (17.92%)", "19,784 single / 0 split (100% single)", "BACEN-regulated barcoded cash/bank voucher."],
    ["voucher -> Voucher", "5,775 (5.56%)", "R$ 379,436.87 (2.37%)", "1,194 single / 4,581 split (79.3% split)", "Store credit & discount tender paired with cards."],
    ["debit_card -> Debit Card", "1,529 (1.47%)", "R$ 217,989.79 (1.36%)", "1,526 single / 3 split (0.2%)", "Instant bank debit settlement channel."],
    ["not_defined -> Not Defined", "3 (0.00%)", "R$ 0.00 (0.00%)", "3 zero-value canceled attempts", "Abandoned checkout attempts without settlement."],
    ["Total (order_payments grain)", "103,886 (100.00%)", "R$ 16,008,872.12 (100.00%)", "96,479 Single (92.87%) / 7,407 Split (7.13%)", "Covers 99,440 paid orders (1 order unpaid)."],
]

ORDERS_PQ_STEPS_ROWS = [
    ["1–2. Source & Promoted Headers", "All 8 raw columns", "Csv.Document(..., Encoding=65001) -> Table.PromoteHeaders.", "99,441 rows x 8 columns ingested"],
    ["3. Changed Type", "3 text cols, 5 timestamps", "Table.TransformColumnTypes: IDs/status → type text; 5 timestamps → type datetime.", "Preserves 32-char hashes & precision"],
    ["4–10. Replaced Value (x7)", "order_status", "Table.ReplaceValue converting all lowercase statuses into standardized Title Case.", "8 operational statuses normalized"],
    ["11. Filtered Rows (Audit)", "order_delivered_*_date", "Audited null distribution without deleting or zero-filling unshipped orders.", "4,908 valid lifecycle nulls retained"],
    ["12. Added Custom (status_group)", "status_group (9th col)", "Table.AddColumn with case-insensitive Text.Lower & List.Contains M-logic.", "Completed 97.02% | In Prog. 1.74% | Failed 1.24%"],
]

PQ_PAYMENTS_CODE = (
    '// Power Query M — olist_order_payments_dataset (Boleto Localization & Title Case)\n'
    '#"Replaced Boleto" = Table.ReplaceValue(\n'
    '    #"Changed Type",\n'
    '    "boleto",\n'
    '    "Boleto (Bank Slip)",\n'
    '    Replacer.ReplaceText,\n'
    '    {"payment_type"}\n'
    '),\n'
    '#"Replaced Card" = Table.ReplaceValue(\n'
    '    #"Replaced Boleto",\n'
    '    "credit_card",\n'
    '    "Credit Card",\n'
    '    Replacer.ReplaceText,\n'
    '    {"payment_type"}\n'
    ')'
)

PQ_ORDERS_TYPES_CODE = (
    '// Power Query M — olist_orders_dataset (Step 3: Explicit Schema Typing)\n'
    '#"Changed Type" = Table.TransformColumnTypes(\n'
    '    #"Promoted Headers",\n'
    '    {\n'
    '        {"order_id",                      type text},\n'
    '        {"customer_id",                   type text},\n'
    '        {"order_status",                  type text},\n'
    '        {"order_purchase_timestamp",      type datetime},\n'
    '        {"order_approved_at",             type datetime},\n'
    '        {"order_delivered_carrier_date",  type datetime},\n'
    '        {"order_delivered_customer_date", type datetime},\n'
    '        {"order_estimated_delivery_date", type datetime}\n'
    '    }\n'
    ')'
)

PQ_ORDERS_STATUS_CODE = (
    '// Power Query M — Step 12: Added Custom Column [status_group] (8 statuses -> 3 groups)\n'
    '#"Added status_group" = Table.AddColumn(\n'
    '    #"Filtered Rows",\n'
    '    "status_group",\n'
    '    each\n'
    '        if Text.Lower([order_status]) = "delivered" then\n'
    '            "Completed"\n'
    '        else if List.Contains(\n'
    '            {"shipped", "invoiced", "processing", "created", "approved"},\n'
    '            Text.Lower([order_status])\n'
    '        ) then\n'
    '            "In Progress"\n'
    '        else if List.Contains(\n'
    '            {"canceled", "unavailable"},\n'
    '            Text.Lower([order_status])\n'
    '        ) then\n'
    '            "Canceled / Failed"\n'
    '        else\n'
    '            "Other",\n'
    '    type text\n'
    ')'
)

EXCEL_DERIVED_COLS_ROWS = [
    ["olist_order_payments_dataset", "Seq", "payment_sequential (103,886 rows)", "Flags Single Payment (92.87%) vs. Split Payment 2+ (7.13%)."],
    ["olist_orders_dataset", "purchase_time_of_day", "order_purchase_timestamp (99,441)", "Customer checkout timing: Morning 22.36%, Afternoon 38.58%, Evening & Night 39.06%."],
    ["olist_order_items_dataset", "total_price", "price + freight_value (112,650)", "Line-item gross value (Sum: R$ 15,843,553.24; Mean: R$ 140.64; Median: R$ 92.32)."],
    ["olist_order_items_dataset", "shipping_date / shipping_time", "shipping_limit_date (112,650)", "Separates seller dispatch SLA deadline into integer calendar date & fractional clock time."],
    ["olist_order_items_dataset", "shipping_hour / time_of_day", "shipping_limit_date (112,650)", "Seller operational SLA dispatch window (kept distinct from customer purchase_time_of_day)."],
    ["olist_order_items_dataset", "Normal distribution", "total_price vs. Mean/Std ($L$2,$L$4)", "Evaluates theoretical Gaussian PDF benchmark against empirical right-skewed distribution."],
]

EXCEL_PAYMENTS_FORMULA_CODE = (
    '// 1. olist_order_payments_dataset — Multi-Tender Sequence Flag [Seq]\n'
    '=IF(\n'
    '    [@[payment_sequential]] = 1,\n'
    '    "Single Payment",\n'
    '    "Split Payment (2+)"\n'
    ')'
)

EXCEL_ORDERS_FORMULA_CODE = (
    '// 2. olist_orders_dataset — Customer Purchase Dayparting [purchase_time_of_day]\n'
    '=IF(\n'
    '    AND(\n'
    '        HOUR([@[order_purchase_timestamp]]) >= 6,\n'
    '        HOUR([@[order_purchase_timestamp]]) < 12\n'
    '    ),\n'
    '    "Morning",\n'
    '    IF(\n'
    '        AND(\n'
    '            HOUR([@[order_purchase_timestamp]]) >= 12,\n'
    '            HOUR([@[order_purchase_timestamp]]) < 18\n'
    '        ),\n'
    '        "Afternoon",\n'
    '        "Evening & Night"\n'
    '    )\n'
    ')'
)

EXCEL_ITEMS_FORMULAS_CODE = (
    '// 3. olist_order_items_dataset — Line-Item Gross Total & Seller SLA Decomposition\n'
    '[total_price]         = [@price] + [@[freight_value]]\n'
    '[shipping_date]       = INT([@[shipping_limit_date]])\n'
    '[shipping_time]       = MOD([@[shipping_limit_date]], 1)\n'
    '[shipping_hour]       = HOUR([@[shipping_limit_date]])\n\n'
    '[time_of_day]         = IFS(\n'
    '                            [@[shipping_hour]] < 6,  "Night",\n'
    '                            [@[shipping_hour]] < 12, "Morning",\n'
    '                            [@[shipping_hour]] < 18, "Afternoon",\n'
    '                            TRUE,                    "Evening"\n'
    '                        )\n\n'
    '[Normal distribution] = NORM.DIST([@[total_price]], $L$2, $L$4, FALSE)'
)

EXCEL_MODEL_REL_ROWS = [
    ["olist_order_items_dataset (order_id)", "olist_orders_dataset (order_id)", "Many-to-One (* : 1)", "Connects 112,650 line items (price, freight_value, total_price) to 99,441 order headers and status_group."],
    ["olist_order_payments_dataset (order_id)", "olist_orders_dataset (order_id)", "Many-to-One (* : 1)", "Connects 103,886 payment transactions (payment_type, installments, Seq) to order headers without fan-out."],
    ["olist_orders_dataset (customer_id)", "olist_customers_dataset (customer_id)", "Many-to-One (* : 1)", "Links orders to customer geography (customer_state_name, customer_region) and customer_unique_id."],
]

DESC_STATS_ROWS = [
    ["Count (N, Line-Item Grain)", "=COUNT(Table[col])", "112,650", "112,650", "112,650"],
    ["Sum (Gross Value)", "=SUM(Table[col])", "R$ 13,591,643.70", "R$ 2,251,909.54", "R$ 15,843,553.24"],
    ["Mean (Arithmetic Average)", "=AVERAGE(Table[col])", "R$ 120.65", "R$ 19.99", "R$ 140.64"],
    ["Median (Q2 / 50th Percentile)", "=MEDIAN(Table[col])", "R$ 74.99", "R$ 16.26", "R$ 92.32"],
    ["Mean vs. Median Skew Gap", "(Mean - Median) / Median", "+60.89%", "+22.94%", "+52.34%"],
    ["Sample Std Deviation (s)", "=STDEV.S(Table[col])", "R$ 183.63", "R$ 15.81", "R$ 190.72"],
    ["Sample Variance (s²)", "=VAR.S(Table[col])", "33,721.42", "249.84", "36,375.79"],
    ["Minimum", "=MIN(Table[col])", "R$ 0.85", "R$ 0.00", "R$ 6.08"],
    ["Maximum", "=MAX(Table[col])", "R$ 6,735.00", "R$ 409.68", "R$ 6,929.31"],
    ["1st Quartile (Q1) – 3rd Quartile (Q3)", "=QUARTILE.INC(col, 1 / 3)", "R$ 39.90 – 134.90", "R$ 13.08 – 21.15*", "R$ 55.22 – 157.94*"],
    ["Interquartile Range (IQR = Q3 - Q1)", "=Q3 - Q1", "R$ 95.00", "R$ 8.07 (8.10*)", "R$ 102.72 (102.70*)"],
    ["Tukey Upper / Lower Fence", "Q3 + 1.5*IQR | Q1 - 1.5*IQR", "R$ 277.40 | -102.60", "R$ 33.26 | R$ 0.98", "R$ 312.01 | -98.86"],
    ["Upper IQR Outliers (> Upper Fence)", '=COUNTIF(col, ">"&Upper)', "8,427 (7.48%)", "11,613 (10.31%)", "8,253 (7.33%)"],
    ["Lower IQR Outliers (< Lower Fence)", '=COUNTIF(col, "<"&Lower)', "0 (0.00%)", "521 (0.46% — free ship)", "0 (0.00%)"],
    ["Total IQR Outliers & Skewness / Kurt.", "(Up+Low)/N | =SKEW | =KURT", "8,427 (7.48%) | 7.92 / 120.83", "12,134 (10.77%) | 5.64 / 59.79", "8,253 (7.33%) | 7.69 / 115.01"],
]

EXCEL_FORMULAS_ROWS = [
    ["1. Dynamic K-th Ranking", "Top 20 Sells (B2:B21)", "=LARGE(olist_order_payments_dataset[payment_value], ROW(A1))", "Extracts Top 20 largest payment settlements dynamically (#1 = R$ 13,664.08; #20 = R$ 3,792.59; Mean = R$ 5,382.99)."],
    ["2. Direct Order Lookup", "Top 20 Sells (C2:E21)", "=XLOOKUP(B2, olist_order_payments_dataset[payment_value], olist_order_payments_dataset[order_id])", "Resolves exact 32-character order_id and payment_type without VLOOKUP column-index fragility."],
    ["3. Nested 3-Table XLOOKUP", "Top 20 Sells (D2:D21)", "=XLOOKUP(XLOOKUP(C2, olist_orders_dataset[order_id], olist_orders_dataset[customer_id]), olist_customers_dataset[customer_id], olist_customers_dataset[customer_region])", "Traverses payments -> orders -> customers in one formula to map high-ticket orders to IBGE macro-regions."],
    ["4. Conditional Basket Rollup", "Top 20 Sells (F2:H21)", "=SUMIF(olist_order_items_dataset[order_id], C2, olist_order_items_dataset[price])  |  =COUNTIF(..., C2)", "Aggregates multi-item merchandise total, freight total, and unit count per ranked order (#1 = 8 items, R$ 13,440 + R$ 224.08)."],
    ["5. Customer Dayparting Logic", "olist_orders_dataset (Col J)", '=IF(AND(HOUR([@[order_purchase_timestamp]])>=6, HOUR(...)<12), "Morning", IF(AND(HOUR(...)>=12, HOUR(...)<18), "Afternoon", "Evening & Night"))', "Classifies 99,441 customer purchase timestamps into chronological shopping windows (77.64% Afternoon–Night)."],
    ["6. Automated Tukey Outlier Audit", "order_items_analys (B10:D17)", '=QUARTILE.INC(col,3)+1.5*(Q3-Q1)  |  =COUNTIF(col, ">"&B13)', "Computes dynamic IQR fences and exact upper/lower outlier counts (11,613 upper + 521 lower = 12,134 freight outliers)."],
    ["7. Parametric Density Benchmark", "olist_order_items_dataset (Col K)", "=NORM.DIST([@[total_price]], $L$2, $L$4, FALSE)", "Benchmarks empirical heavy-tailed line items (Skew = 7.69) against theoretical Gaussian density."],
]

TOP5_ORDERS_ROWS = [
    ["#1", "03caa2c082116e1d31e67e9ae3700499", "Southeast (RJ)", "Credit Card (1 mo)", "8", "R$ 13,440.00", "R$ 224.08", "R$ 13,664.08"],
    ["#2", "736e1922ae60d0d6a89247b851902527", "Southeast (ES)", "Boleto (Bank Slip)", "4", "R$ 7,160.00", "R$ 114.88", "R$ 7,274.88"],
    ["#3", "0812eb902a67711a1cb742b3cdaa65ae", "Central-West (MS)", "Credit Card (8 mo)", "1", "R$ 6,735.00", "R$ 194.31", "R$ 6,929.31"],
    ["#4", "fefacc66af859508bf1a7934eab1e97f", "Southeast (ES)", "Boleto (Bank Slip)", "1", "R$ 6,729.00", "R$ 193.21", "R$ 6,922.21"],
    ["#5", "f5136e38d1a14a4dbd87dff67da82701", "Central-West (DF)", "Boleto (Bank Slip)", "1", "R$ 6,499.00", "R$ 227.66", "R$ 6,726.66"],
    ["Top 20 Mean", "20 High-Ticket Orders (#20 = R$ 3,792.59)", "13 SE / 3 CW / 2 S / 2 NE", "13 Card / 6 Boleto / 1 Debit", "3.1 avg", "R$ 5,214.18", "R$ 168.81", "R$ 5,382.99"],
]

TIME_OF_DAY_ROWS = [
    ["Morning", "06:00 – 11:59 (6 hours)", "22,240", "22.36%", "~3,707 orders/hr", "Lowest volume window; routine morning workplace checkouts."],
    ["Afternoon", "12:00 – 17:59 (6 hours)", "38,361", "38.58%", "~6,394 orders/hr (Peak)", "Highest hourly checkout velocity (1.98x evening hourly density)."],
    ["Evening & Night", "18:00 – 05:59 (12 hours)", "38,840", "39.06%", "~3,237 orders/hr", "Largest total block; post-work browsing tapering after midnight."],
    ["Combined Midday–Early Morning", "12:00 – 05:59 (18 hours)", "77,201", "77.64%", "Primary Promo Window", "Captures >3 of every 4 marketplace orders across Brazil."],
]

CATEGORY_PARETO_ROWS = [
    ["1", "Health & Beauty (health_beauty)", "9,670", "8,836", "R$ 1,258,681.34", "R$ 182,566.73", "R$ 1,441,248.07", "9.10%", "9.10%"],
    ["2", "Watches & Gifts (watches_gifts)", "5,991", "5,624", "R$ 1,205,005.68", "R$ 100,535.93", "R$ 1,305,541.61", "8.24%", "17.34%"],
    ["3", "Bed Bath Table (bed_bath_table)", "11,115", "9,417", "R$ 1,036,988.68", "R$ 204,693.04", "R$ 1,241,681.72", "7.84%", "25.17%"],
    ["4", "Sports & Leisure (sports_leisure)", "8,641", "7,720", "R$ 988,048.97", "R$ 168,607.51", "R$ 1,156,656.48", "7.30%", "32.47%"],
    ["5", "Computers & Acc. (computers_accessories)", "7,827", "6,689", "R$ 911,954.32", "R$ 147,318.08", "R$ 1,059,272.40", "6.69%", "39.16%"],
    ["6", "Furniture & Decor (furniture_decor)", "8,334", "6,449", "R$ 729,762.49", "R$ 172,749.30", "R$ 902,511.79", "5.70%", "44.86%"],
    ["7", "Housewares (housewares)", "6,964", "5,884", "R$ 632,248.66", "R$ 146,149.11", "R$ 778,397.77", "4.91%", "49.77%"],
    ["8", "Cool Stuff (cool_stuff)", "3,796", "3,632", "R$ 635,290.85", "R$ 84,039.10", "R$ 719,329.95", "4.54%", "54.31%"],
    ["9", "Auto (auto)", "4,235", "3,897", "R$ 592,720.11", "R$ 92,664.21", "R$ 685,384.32", "4.33%", "58.64%"],
    ["10", "Garden Tools (garden_tools)", "4,347", "3,518", "R$ 485,256.46", "R$ 98,962.75", "R$ 584,219.21", "3.69%", "62.32%"],
    ["Top 10", "13.9% of 72 English Categories", "70,920", "—", "R$ 8,475,957.56", "R$ 1,398,285.76", "R$ 9,874,243.32", "62.32%", "Top 5 = 39.16%"],
]

PBI_REL_ROWS = [
    ["public order_items [order_id]", "public orders [order_id]", "Many-to-One (*:1)", "Single", "Propagates order status, date, and customer context to 112,650 line items."],
    ["public order_items [product_id]", "public products [product_id]", "Many-to-One (*:1)", "Single", "Slices item revenue by 32,951 SKUs and physical product attributes."],
    ["public products [product_category_name]", "public product_category_name_translation", "Many-to-One (*:1)", "Single", "Snowflake lookup translating 72 categories to Title Case English labels."],
    ["public order_items [seller_id]", "public sellers [seller_id]", "Many-to-One (*:1)", "Single", "Links line items to 3,095 sellers and 5 IBGE seller macro-regions."],
    ["public order_payments [order_id]", "public orders [order_id]", "Many-to-One (*:1)", "Single", "Isolates 103,886 payment transactions from line-item fan-out."],
    ["public order_reviews [order_id]", "public orders [order_id]", "Many-to-One (*:1)", "Single", "Connects 99,224 star ratings directly to delivery SLA status on orders."],
    ["public orders [customer_id]", "public customers [customer_id]", "One-to-One (1:1)", "Both", "Maps each order to customer state, IBGE region, and customer_unique_id."],
    ["Dim_Calendar [Date] / geolocation ZIP", "orders [order_purchase_timestamp] / ZIP", "1:* Date & 1:N Spatial", "Single", "Continuous CALENDARAUTO() time intelligence + 19,011-ZIP map centroids."],
]

DAX_CATALOG_ROWS = [
    ["Total Revenue", "_Measures (Measure)", "R$ 15,843,553.24", "SUM(price) + SUM(freight_value) across 112,650 order_items."],
    ["Product Revenue", "_Measures (Measure)", "R$ 13,591,643.70", "Net merchandise revenue (excluding R$ 2.25M freight); SUMX gross check."],
    ["Average Order Value", "_Measures (Measure)", "R$ 159.33", "DIVIDE([Total Revenue], DISTINCTCOUNT(orders[order_id]), 0) across 99,441 orders."],
    ["YoY Growth (Like-for-Like)", "_Measures (Measure)", "+139.42%", "Compares Jan–Aug 2018 (R$ 8.64M) vs. Jan–Aug 2017 (R$ 3.61M), fixing 21.01% bias."],
    ["Repeat Customer Rate %", "_Measures (Measure)", "3.12% (2,997)", "Share of 96,096 customer_unique_id buyers with >1 distinct order_id."],
    ["CLV", "_Measures (Measure)", "R$ 164.87", "DIVIDE([Total Revenue], DISTINCTCOUNT(customers[customer_unique_id]), 0)."],
    ["Avg Review Score", "_Measures (Measure)", "4.09 ★", "AVERAGE(order_reviews[review_score]) across 99,224 ratings."],
    ["Credit Card Share", "_Measures (Measure)", "78.34% value", "CONTAINSSTRING(payment_type, \"credit\") share of R$ 16.01M payment value."],
    ["Freight Share %", "_Measures (Measure)", "14.21%", "DIVIDE(SUM(freight_value), [Total Revenue], 0) shipping cost burden."],
    ["Delivery Days", "public orders (Column)", "12.50d (12.56d exact)", "DATEDIFF(purchase, delivered, DAY) on 96,476 delivered orders; BLANK() if null."],
    ["Delivery Status", "public orders (Column)", "On-Time / Delayed", "Compares delivered_customer_date <= estimated_delivery_date (BLANK() if unshipped)."],
    ["On-Time Delivery Rate", "_Measures (Measure)", "91.89% (~93% DAY)", "DIVIDE(On-Time delivered orders, All delivered orders, 0)."],
    ["Customer Type & State_Brazil", "public customers (Cols)", "Repeat / One-Time", "ALLEXCEPT(..., customer_unique_id) buyer flag & \"<State>, Brazil\" Bing geocoder key."],
]

DAX_CODE_BLOCK_1 = (
    '// 1. Core Financial & Like-for-Like YoY Growth Measures (_Measures)\n'
    'Total Revenue = SUM(\'public order_items\'[price]) + SUM(\'public order_items\'[freight_value])\n'
    'Average Order Value = DIVIDE([Total Revenue], DISTINCTCOUNT(\'public orders\'[order_id]), 0)\n'
    'Freight Share % = DIVIDE(SUM(\'public order_items\'[freight_value]), [Total Revenue], 0)\n\n'
    'YoY Growth (Jan-Aug Like-for-Like) =\n'
    'VAR MaxDate = MAX(\'public orders\'[order_purchase_timestamp])  // 2018 cutoff: August\n'
    'VAR MaxYear = YEAR(MaxDate)\n'
    'VAR MaxMonth = MONTH(MaxDate)\n'
    'VAR CurrRev = CALCULATE([Total Revenue], FILTER(ALL(Dim_Calendar),\n'
    '              YEAR(Dim_Calendar[Date]) = MaxYear && MONTH(Dim_Calendar[Date]) <= MaxMonth))\n'
    'VAR PrevRev = CALCULATE([Total Revenue], FILTER(ALL(Dim_Calendar),\n'
    '              YEAR(Dim_Calendar[Date]) = MaxYear - 1 && MONTH(Dim_Calendar[Date]) <= MaxMonth))\n'
    'RETURN DIVIDE(CurrRev - PrevRev, PrevRev, BLANK())  // Yields +139.42% (R$ 8.64M vs R$ 3.61M)'
)

DAX_CODE_BLOCK_2 = (
    '// 2. True Customer Retention, Payment Channel & Logistics SLA Measures\n'
    'Repeat Customer Rate % =\n'
    'VAR TotalUnique = DISTINCTCOUNT(\'public customers\'[customer_unique_id])\n'
    'VAR RepeatBuyers = COUNTROWS(FILTER(VALUES(\'public customers\'[customer_unique_id]),\n'
    '                   CALCULATE(DISTINCTCOUNT(\'public orders\'[order_id])) > 1))\n'
    'RETURN DIVIDE(RepeatBuyers, TotalUnique, 0)  // 2,997 / 96,096 = 3.12%\n\n'
    'Credit Card Share =\n'
    'VAR CardRev = CALCULATE(SUM(\'public order_payments\'[payment_value]),\n'
    '              CONTAINSSTRING(\'public order_payments\'[payment_type], "credit"))\n'
    'RETURN DIVIDE(CardRev, SUM(\'public order_payments\'[payment_value]), 0)  // 78.34%\n\n'
    'Delivery Days = IF(NOT(ISBLANK(\'public orders\'[order_delivered_customer_date])) &&\n'
    '    \'public orders\'[order_delivered_customer_date] >= \'public orders\'[order_purchase_timestamp],\n'
    '    DATEDIFF(\'public orders\'[order_purchase_timestamp], \'public orders\'[order_delivered_customer_date], DAY), BLANK())\n\n'
    'Delivery Status = IF(ISBLANK(\'public orders\'[order_delivered_customer_date]), BLANK(),\n'
    '    IF(\'public orders\'[order_delivered_customer_date] <= \'public orders\'[order_estimated_delivery_date],\n'
    '        "On-Time", "Delayed"))\n\n'
    'On-Time Delivery Rate = DIVIDE(\n'
    '    CALCULATE(COUNTROWS(\'public orders\'), \'public orders\'[Delivery Status] = "On-Time"),\n'
    '    CALCULATE(COUNTROWS(\'public orders\'), NOT(ISBLANK(\'public orders\'[Delivery Status]))), 0)'
)

PBI_PAGES_ROWS = [
    ["Page 1: Executive Summary", "4 KPI Cards (Total Revenue R$ 15.84M, Orders 99,441, AOV R$ 159.33, YoY +139.42%); Monthly Revenue Line (Jan 2017–Aug 2018); Revenue by IBGE Region Bar; Order Status Donut.", "Proves 8.6x scaling to Nov 2017 Black Friday peak (R$ 1,179.14K), 97.02% order completion, and 64.58% Southeast share."],
    ["Page 2: Customer Segment", "4 KPI Cards (Unique Buyers 96,096, Repeat Rate 3.12%, CLV R$ 164.87, Avg Review 4.09 ★); Top States Bar (customer_state_name); 27-State Filled Map (State_Brazil); Repeat vs. One-Time Donut.", "Exposes 96.88% one-time buyer bottleneck and SP's 37.38% (R$ 5.92M) dominance across 40,302 unique buyers."],
    ["Page 3: Product & Payment", "4 KPI Cards (Items 112,650, Avg Item Price R$ 120.65, Credit Card Share 78.34%, Avg Installments 2.85); Top 10 English Categories Bar; Payment Method Donut; Installments (1–10 mo) Combo Chart.", "Shows Top 10 categories = 62.32% revenue and 10-mo installments lifting avg payment 3.7x to R$ 415.09 (5,328 txns)."],
    ["Page 4: Logistics & Delivery", "4 KPI Cards (Avg Delivery 12.56d / 12.50d, On-Time Rate 91.89% / ~93%, Total Freight R$ 2.25M, Freight Share 14.21%); Regional Delivery Days Bar; On-Time vs. Delayed SLA & Review Impact; Monthly Speed & SLA Combo.", "Isolates North (22.59d) & NE (20.01d, 85.7% SLA) delays, -1.72 ★ late penalty (4.29 -> 2.57 ★), and 54% recovery to 7.73d."],
]

PBI_DEBUG_ROWS = [
    ["1. False 0% Repeat Customer Rate", "orders[customer_id] generates a fresh hash per order (99,441 unique IDs).", "Rewrote Repeat Rate %, CLV, and Customer Type using customers[customer_unique_id] + ALLEXCEPT.", "Revealed true 96,096 buyers & 3.12% (2,997) repeat rate."],
    ["2. Distorted Installment Line & Axis", "Secondary Y2 axis defaulted to SUM(payment_value); sparse 0 & 11–24 mo cluttered X-axis.", "Switched Y2 to Average of payment_value and filtered axis to core 1–10 monthly installments.", "Clean monotonic ticket curve: R$ 112.42 (1 mo) -> R$ 415.09 (10 mo)."],
    ["3. Conditional Gradient on Gridlines", "Gradient fill rule accidentally bound to chart gridlines instead of bar columns.", "Moved #DBEAFE -> #1E3A8A rule to Bars; applied crimson #E11D48 alert color to North/NE delays.", "High-contrast executive visual hierarchy across all 4 pages."],
    ["4. Raw snake_case Category Labels", "Portuguese/snake_case names & 610 blank categories fragmented Top-N visuals.", "Applied Power Query Text.Proper + underscore replace and mapped 610 blanks to 'other' (72nd row).", "Clean English labels (Health & Beauty #1 at R$ 1,441.2K)."],
    ["5. Partial-Year YoY Distortion (21.01%)", "Dataset ends Aug 2018; full-year card compared 8 months of 2018 against 12 months of 2017.", "Restricted trend visuals to Jan 2017–Aug 2018 and authored like-for-like Jan–Aug YoY DAX.", "Reconciled 21.01% unadjusted card vs. +139.42% fair 8-month YoY."],
]

HYPOTHESES_ROWS = [
    ["H-01", "Repeat customer loyalty is a major driver of Olist's 2017–2018 revenue expansion.", "96.88% (93,099) of 96,096 buyers order once; repeat rate is 3.12% (2,997); CLV (R$ 164.87) ≈ AOV (R$ 159.33).", "Rejected (Growth is acquisition-led)"],
    ["H-02", "Longer credit-card installment plans significantly expand average checkout ticket value.", "10-month installments (5,328 txns) average R$ 415.09 — 3.7x higher than 1-month payments (R$ 112.42; 52,546 txns).", "Confirmed (+269% ticket lift)"],
    ["H-03", "Carrier delivery SLA breaches are the primary operational cause of low customer star ratings.", "On-time deliveries (88,649; 91.89%) average 4.29 ★ vs. 2.57 ★ on delayed orders (7,827; 8.11%) — a -1.72 ★ drop.", "Confirmed (-1.72 ★ penalty)"],
    ["H-04", "Vouchers operate primarily as standalone payment methods similar to Boleto bank slips.", "Boleto is 100% single-tender (19,784), whereas 79.3% of Voucher rows (4,581 / 5,775) are split-tender with Credit Cards.", "Rejected (Split discount tender)"],
    ["H-05", "Marketplace customer demand and seller supply are geographically balanced across Brazil's 5 regions.", "Southeast holds 64.58% of revenue and 73.89% of sellers; North (0.16% sellers) & NE (1.81%) wait 20.0–22.6 days.", "Rejected (Severe SE skew)"],
]

FINDINGS_LIST = [
    (
        "Finding F-01 — Rapid 8.6x Marketplace Scaling & +139.42% Like-for-Like YoY Growth",
        "Monthly Gross Itemized Revenue (`order_items`, `N = 112,650` items across `99,441` total orders) from Jan 2017 through Aug 2018.",
        "Monthly gross revenue expanded **8.6x** from **R$ 137,188** in Jan 2017 to a Black Friday peak of **R$ 1,179,144** in Nov 2017, sustaining over **R$ 1.0M/month** throughout Jan–Aug 2018. On an equal 8-month comparison (Jan–Aug 2018 **R$ 8,643,531.14** vs. Jan–Aug 2017 **R$ 3,610,270.15**), revenue grew **+139.42%** while maintaining a **97.02% (`96,478` orders)** completion rate.",
        "Olist achieved product-market scale and sustained post-Black-Friday demand plateaus; growth focus must now shift from pure customer acquisition toward unit economics, retention, and pre-peak carrier capacity.",
    ),
    (
        "Finding F-02 — Checkout-to-Item Variance (R$ 165,318.88 / 1.03%) Pinpoints Pre-Shipment Stockout Leakage",
        "Cross-table reconciliation between `order_payments` (`103,886` transactions; `99,440` paid orders) and `order_items` (`112,650` items; `98,666` itemized orders).",
        "Recorded checkout settlements total **R$ 16,008,872.12** (`R$ 16.01M`), exceeding itemized gross revenue of **R$ 15,843,553.24** (`R$ 13,591,643.70` product + **R$ 2,251,909.54** freight) by exactly **R$ 165,318.88 (1.03%)**. This gap belongs to **775 paid orders** classified as `Canceled` (`625` total) or `Unavailable` (`609` total) that never progressed to line-item fulfillment, explaining why all-order AOV is **R$ 159.33** versus **R$ 160.58** across itemized orders.",
        "Eliminating merchant stockouts (`609` unavailable orders) via real-time inventory synchronization directly recovers ~R$ 100K+ in paid demand that buyers already committed at checkout.",
    ),
    (
        "Finding F-03 — Extreme Southeast & São Paulo Concentration Creates Structural Supply-Demand Asymmetry",
        "Gross revenue, customer count (`customers`), and active merchant footprint (`sellers`, `N = 3,095`) across 27 states and 5 IBGE macro-regions.",
        "The **Southeast generates 64.58% (R$ 10,232,324)** of national revenue, led by **São Paulo at 37.38% (R$ 5,921,678 across `40,302` unique buyers)**; the Top 3 states (**SP, RJ 13.44%, MG 11.72%**) represent **62.54%** of sales (versus **R$ 10.1K** in Roraima). Supply is even more concentrated: **73.89% (`2,287`) of sellers** reside in the Southeast and **21.58% (`668`)** in the South, leaving Northeast (**11.87% revenue vs. 1.81% sellers**) and North (**2.59% revenue vs. 0.16% sellers**) severely undersupplied.",
        "Over-reliance on Southeast sellers forces cross-country parcel transit into northern states, inflating freight ratios and doubling delivery wait times in high-potential growth regions.",
    ),
    (
        "Finding F-04 — Single-Order Retention Bottleneck (96.88% One-Time Buyers) Compresses CLV Near AOV",
        "Longitudinal buyer tracking via `customers.customer_unique_id` (`N = 96,096` true buyers across `99,441` orders).",
        "Exactly **93,099 unique customers (96.88%)** purchased only once, leaving just **2,997 returning buyers (3.12% repeat rate)** accounting for `3,345` repeat orders. Consequently, Customer Lifetime Value (**R$ 164.87**) sits barely **3.48% above** single-order AOV (**R$ 159.33**) despite strong overall review sentiment (**4.09 ★** across `99,224` reviews).",
        "Acquisition without lifecycle CRM leaves Olist's largest revenue lever untapped: lifting the repeat rate from `3.12%` to `6.0%+` (~2,770 additional returning buyers) unlocks **~R$ 478K+** in gross revenue at near-zero CAC.",
    ),
    (
        "Finding F-05 — Category Pareto Concentration: Top 10 Categories (13.9%) Generate 62.32% of Gross Revenue",
        "Product revenue distribution across `72` English-translated categories (`112,650` sold items; `610` blank SKUs mapped to `'other'`).",
        "The **Top 5 categories capture 39.16% (R$ 6.20M)** and the **Top 10 categories (13.9%) capture 62.32% (R$ 9,874,243.32)** of itemized revenue. Five categories surpass R$ 1.0M: **Health & Beauty (R$ 1,441.2K; 9.10%)**, **Watches & Gifts (R$ 1,305.5K; 8.24%)**, **Bed Bath Table (R$ 1,241.7K; 7.84%)**, **Sports & Leisure (R$ 1,156.7K; 7.30%)**, and **Computers & Accessories (R$ 1,059.3K; 6.69%)**.",
        "Because #1 Health & Beauty (`9,670` items) and #3 Bed Bath Table (`11,115` items) are naturally replenishable household/personal goods, they are ideal anchor verticals for automated Day-30 reorder incentives.",
    ),
    (
        "Finding F-06 — Installment Financing Multiplies Average Payment Ticket by 3.7x at 10 Months",
        "Payment transaction volume and mean settlement value by `payment_installments` (`order_payments`, `103,886` rows; `103,543` across `1–10` months; overall mean `2.85` installments).",
        "While single-month settlements dominate transaction count (**52,546 payment transactions** averaging **R$ 112.42**), extended credit financing scales basket values monotonically: **8-month plans (`4,268` txns)** average **R$ 307.74**, and **10-month plans (`5,328` payment transactions)** reach **R$ 415.09 — 3.7x larger** than 1-month checkouts, enabling Credit Cards to capture **78.34% (R$ 12.54M)** of payment value (`73.92%` of transactions).",
        "Installment duration is Olist's strongest AOV expansion mechanism; surfacing interest-free 6–10 month installment badges on carts above R$ 200 directly encourages premium SKU upsells.",
    ),
    (
        "Finding F-07 — Late Deliveries Trigger a -1.72 Star Satisfaction Collapse",
        "Average `review_score` segmented by `Delivery Status` across `96,476` delivered orders (`order_reviews` joined to `orders`).",
        "On-time deliveries (`88,649` orders; `91.89%` exact timestamp SLA / `~93%` calendar-day `DATEDIFF`) earn **4.29 ★**, whereas delayed deliveries (`7,827` orders; `8.11%`) plunge to **2.57 ★** (`-1.72 ★` penalty). Delays concentrate heavily in the **North (22.59 days)** and **Northeast (20.01 days; 85.7% on-time)** versus the **Southeast (10.75 days; 92.6% on-time)** against a national mean of **12.56 days** (`12.50d` calendar-day) and **14.21%** freight share.",
        "Logistics SLA failure—not merchandise quality—drives detractors; cutting North/Northeast transit below 14 days via regional 3PL cross-docking directly protects marketplace trust.",
    ),
    (
        "Finding F-08 — Post-Crisis Logistics Overhaul Cut Delivery Lead Times by 54% Between Mar and Aug 2018",
        "20-month longitudinal trajectory of monthly average delivery days and on-time SLA rate (Jan 2017 – Aug 2018).",
        "Two carrier stress events hit Olist: **Nov 2017 Black Friday (15.16 days; 85.69% on-time)** and the **Feb–Mar 2018 postal bottleneck**, where lead times peaked at **16.95 days** (Feb) and on-time SLA hit a trough of **78.64%** (Mar). Subsequent carrier optimization reduced average delivery speed by **54% down to 7.73 days in Aug 2018**, achieving a **98.64% on-time SLA peak in Jun 2018**.",
        "The Q2–Q3 2018 turnaround proves sub-9-day national fulfillment is achievable under normal load, but pre-contracted surge carrier capacity is essential before November peak volume.",
    ),
    (
        "Finding F-09 — Extreme Right-Skewness (Skew = 7.69) & Bulk B2B Orders Pull Mean Item Value +52% Above Median",
        "Parametric and non-parametric descriptive statistics across `N = 112,650` line items (`order_items_analys` & `Top 20 Sells`).",
        "Line-item `total_price` exhibits heavy right-skewness (**Skewness = 7.69**, **Kurtosis = 115.01**, **Std Dev = R$ 190.72**), pulling the mean (**R$ 140.64**) **+52.34% above the median (R$ 92.32; IQR = R$ 102.72)** across **8,253 (7.33%)** upper outliers—led by `#1` Order `03caa2...` (RJ, `8` items, **R$ 13,664.08**) and a Top 20 mean of **R$ 5,382.99**. Freight (`Mean R$ 19.99`, `Median R$ 16.26`) contains **12,134 (10.77%)** total IQR outliers (**11,613 / 10.31% upper** heavy-cargo shipments + **521 / 0.46% lower** zero-freight promos).",
        "Reporting mean ticket values alone overstates typical consumer spending; executive KPI tracking should pair parametric AOV (`R$ 159.33`) with median basket benchmarks (`R$ 92.32`/item) and dedicated B2B bulk-order tiers.",
    ),
    (
        "Finding F-10 — 77.64% of Customer Purchases Occur Between Midday and Early Morning (12:00–05:59), Peaking in Afternoon Velocity",
        "Customer checkout dayparting on `orders.order_purchase_timestamp` (`N = 99,441` orders), governed separately from seller `shipping_limit_date`.",
        "Exactly **77,201 orders (77.64%)** are placed between midday and early morning (`12:00–05:59`): **Evening & Night (`18:00–05:59`, 12 hrs)** captures the largest volume at **38,840 orders (39.06%; ~3,237/hr)**, closely trailed by **Afternoon (`12:00–17:59`, 6 hrs)** at **38,361 orders (38.58%)**, which delivers the **highest hourly checkout intensity (~6,394 orders/hr — 1.98x evening density)**, while **Morning (`06:00–11:59`)** accounts for **22,240 (22.36%; ~3,707/hr)**.",
        "Concentrating CRM push notifications, paid retargeting bids, and flash-sale launches into the `12:00–22:00` high-velocity window maximizes conversion efficiency per marketing real spent.",
    ),
    (
        "Finding F-11 — Boleto Sustains 17.92% Cash-Inclusive Revenue (100% Single-Tender), While 79.3% of Vouchers Act as Split Credits",
        "Multi-tender payment sequence decomposition (`payment_sequential` / `Seq`) across `103,886` `order_payments` transactions.",
        "Overall, **92.87% (`96,479` rows)** settle via a Single Payment and **7.13% (`7,407` rows)** via Split Payments. **Boleto (Bank Slip)** generates **R$ 2,869,361.27 (17.92% value; 19,784 txns / 19.04%)** at **100% single-tender**, serving unbanked and credit-averse shoppers (including 6 of the Top 20 highest-value orders), whereas **79.3% of Voucher transactions (`4,581` of `5,775`)** occur as split-tender checkouts paired with Credit Cards.",
        "Checkout UX must preserve frictionless one-click `Voucher + Credit Card` split settlement for loyalty coupons while adding instant confirmation rails alongside Boleto to accelerate cash-slip dispatch.",
    ),
]

RECOMMENDATIONS_ROWS = [
    ["R-01. Launch Day-30 Post-Delivery Replenishment & Voucher Loop", "96.88% one-time buyers (3.12% repeat); Health & Beauty (#1, R$ 1.44M) & Bed Bath Table (#3, R$ 1.24M); 79.3% Voucher+Card split usage.", "CRM & Retention Lead | Q1–Q2 (60 Days)", "Lift Repeat Rate 3.12% -> 6.0%+ (+R$ 478K+ organic gross revenue).", "Margin dilution from excessive coupons -> Gate R$ 20 split-vouchers to >=R$ 120 carts on >=4 ★ delivered orders."],
    ["R-02. Deploy North/Northeast 3PL Hubs & Regional Seller Onboarding", "North (22.59d; 0.16% sellers) & NE (20.01d; 85.7% SLA; 1.81% sellers) vs. SE (10.75d; 73.89% sellers); -1.72 ★ late rating collapse.", "Logistics & Marketplace Supply | Q2–Q4 (6 Months)", "Cut North/NE lead time < 14.0 days; lift NE on-time SLA 85.7% -> >=93.0%.", "Fixed 3PL warehouse underutilization -> Start with asset-light cross-dock partners in Salvador (BA) & Recife (PE) for Top 500 SKUs."],
    ["R-03. Promote 6–10 Month Financing Badges on R$ 200+ Carts & Instant Slip Rails", "10-mo avg payment R$ 415.09 (3.7x 1-mo R$ 112.42); Credit Card 78.34% value; Boleto 17.92% value (6 of Top 20 B2B orders).", "Payments & Checkout PM | Q1 (45 Days)", "Expand all-order AOV R$ 159.33 -> R$ 180.00+ (+13% basket lift).", "Installment MDR/chargeback cost -> Co-fund 6–10 mo interest-free tiers with high-margin Watch/Tech sellers & add instant Pix/Boleto alerts."],
    ["R-04. Daypart Promo Pushes & Retargeting Bids to 12:00–22:00 Window", "77.64% (77,201) of orders occur 12:00–05:59; Afternoon peaks at ~6,394 orders/hr (38.58%) + Evening/Night 39.06% vs. Morning 22.36%.", "Performance Marketing | Immediate (14 Days)", "+10–15% promo conversion rate & -12% wasted morning ad spend.", "Ad auction CPC inflation during prime hours -> Trigger automated CRM push/email at 12:15 & 19:00 before paid social bid multipliers."],
    ["R-05. Lock Pre-Peak Carrier Surge SLAs & Automated Low-Stock Buffers", "Nov 2017 Black Friday dip (85.69% SLA), Mar 2018 crisis (78.64% SLA / 16.95d), and 609 Unavailable + 625 Canceled orders (R$ 165.3K gap).", "Supply Chain & Ops | 30 Days Pre-Q4/Q1", "Sustain >=95.0% On-Time SLA, >=4.25 ★ reviews, & <0.30% stockout rate.", "Seller inventory sync lag -> Enforce automated SKU pause at <=2 units and diversify regional backup carriers 30 days pre-Black Friday."],
]

PARITY_AUDIT_ROWS = [
    ["Gross Itemized Revenue", "R$ 15,843,553.24 (112,650 rows)", "R$ 15,843,553.24 (order_items_analys D7)", "R$ 15.84M (Total Revenue card)", "R$ 15,843,553.24 (Slides 2, 4, 19)"],
    ["Checkout Payment Value", "R$ 16,008,872.12 (103,886 rows)", "R$ 16,008,872.12 (PivotChart&Table B7)", "R$ 16.01M (Page 3 Donut total)", "R$ 16,008,872.12 (Slides 2, 11)"],
    ["Total Orders & AOV", "99,441 orders | R$ 159.33 (160.58*)", "99,441 rows (olist_orders_dataset)", "99.441K | R$ 159.33 AOV card", "99,441 | R$ 159.33 / R$ 160.58 (Slide 2)"],
    ["Jan–Aug YoY Growth", "+139.42% (8.64M vs. 3.61M)", "Verified monthly pivot series", "+139.42% remediated DAX (21.01% raw)", "+139.42% (Slides 4, 19)"],
    ["Unique Buyers & Repeat %", "96,096 buyers | 3.12% (2,997)", "96,096 unique customer_unique_id", "96,096 | 3.12% | CLV R$ 164.87", "96,096 | 3.12% | R$ 164.87 (Slide 9)"],
    ["Installments (1 vs 10 mo)", "52,546 (R$ 112.42) vs 5,328 (415.09)", "103,886 order_payments rows", "Page 3 Combo (1–10 mo, Avg R$)", "52,546 & 5,328 payment txns (Slide 12)"],
    ["Delivery SLA & Review Drop", "12.56d | 91.89% | 4.29 -> 2.57 ★", "4,908 valid nulls preserved", "12.50d / ~93% (DATEDIFF DAY)", "12.56d | 91.89% | -1.72 ★ (Slides 13–14)"],
    ["Customer Purchase Timing", "22,240 / 38,361 / 38,840 (77.64%)", "purchase_time_of_day (Col J)", "Complemented by monthly trends", "Morning -> Afternoon -> Evening (Slide 17)"],
]

AI_DISCLOSURE_ROWS = [
    ["1. Relational Schema & ERD", "Google Gemini", "Generate DBML table definitions and PK/FK cardinalities across all 9 Olist CSV structures for dbdiagram.io.", "Validated all 9 PK/FK keys against PostgreSQL create_tables.sql; enforced VARCHAR(5) on postal prefixes."],
    ["2. Python & OpenRefine Cleaning", "Google Gemini", "Draft Unicode NFKD accent-stripping scripts, Brazil GPS bounding-box filter, and OpenRefine GREL IBGE/imputation formulas.", "Executed interactive Key Collision clustering (611 -> 574 seller cities), verified 0 'Other' regions, and reconciled Row Bridge."],
    ["3. Excel Power Query M-Code", "Google Gemini", "Author case-insensitive status_group M-expression using Text.Lower and List.Contains plus Boleto localization rule.", "Applied 12-step ETL in Excel Power Query, preserved 4,908 valid null delivery dates, and verified 97.02% Completed share."],
    ["4. Excel Statistical Formulas", "Google Gemini", "Review nested 3-table XLOOKUP, dynamic IQR outlier fences (QUARTILE.INC + COUNTIF), and dayparting IF/AND/HOUR logic.", "Built order_items_analys, Top 20 Sells (#1 R$ 13,664.08), and separated seller shipping_limit_date from purchase timestamps."],
    ["5. Power BI DAX Engineering", "Google Gemini", "Diagnose customer_unique_id retention DAX, CONTAINSSTRING Credit Card Share, Delivery SLA measures, and like-for-like YoY DAX.", "Verified every DAX output against PostgreSQL/Excel ground truth (3.12% repeat, 78.34% card share, +139.42% Jan–Aug YoY)."],
    ["6. Interactive HTML Slide Deck", "Google Gemini", "Structure 20-slide Reveal.js defense deck with 14 minimalist SVG charts and 27-state interactive Brazil choropleth.", "Audited data grains (52,546 payment transactions), chronological time-of-day bars, and 0 layout overflows for oral defense."],
    ["7. Technical Report Automation", "Google Gemini", "Structure python-docx formatting helpers, monochrome-blue matplotlib figures, and cross-artifact reconciliation tables.", "Independently verified 100% of figures, formulas, and findings to ensure full oral explainability under Syllabus Section 7."],
]


# ==============================================================================
# 3. WORD (.DOCX) XML & STYLING HELPERS
# ==============================================================================

def set_cell_shading(cell, fill_hex: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill_hex)
    tc_pr.append(shd)


def set_cell_margins(cell, top=36, bottom=36, left=55, right=55) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_mar = OxmlElement("w:tcMar")
    for side, val in [("top", top), ("bottom", bottom), ("left", left), ("right", right)]:
        node = OxmlElement(f"w:{side}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tc_mar.append(node)
    tc_pr.append(tc_mar)


def set_table_borders(table, border_color=HEX_BORDER) -> None:
    tbl_pr = table._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for side in ["top", "left", "bottom", "right", "insideH", "insideV"]:
        edge = OxmlElement(f"w:{side}")
        edge.set(qn("w:val"), "single")
        edge.set(qn("w:sz"), "4")
        edge.set(qn("w:space"), "0")
        edge.set(qn("w:color"), border_color)
        borders.append(edge)
    tbl_pr.append(borders)


def set_callout_borders(table, left_color=HEX_NAVY, box_color="BFDBFE") -> None:
    tbl_pr = table._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for side in ["top", "bottom", "right"]:
        edge = OxmlElement(f"w:{side}")
        edge.set(qn("w:val"), "single")
        edge.set(qn("w:sz"), "4")
        edge.set(qn("w:space"), "0")
        edge.set(qn("w:color"), box_color)
        borders.append(edge)
    left_edge = OxmlElement("w:left")
    left_edge.set(qn("w:val"), "single")
    left_edge.set(qn("w:sz"), "18")
    left_edge.set(qn("w:space"), "0")
    left_edge.set(qn("w:color"), left_color)
    borders.append(left_edge)
    tbl_pr.append(borders)


def add_word_field(paragraph, field_name: str, font_name: str, size_pt: float, color: RGBColor, bold: bool = False) -> None:
    run_begin = paragraph.add_run()
    run_begin.font.name = font_name
    run_begin.font.size = Pt(size_pt)
    run_begin.font.color.rgb = color
    run_begin.bold = bold
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    run_begin._r.append(fld_begin)

    run_instr = paragraph.add_run()
    run_instr.font.name = font_name
    run_instr.font.size = Pt(size_pt)
    run_instr.font.color.rgb = color
    run_instr.bold = bold
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = f" {field_name} "
    run_instr._r.append(instr)

    run_sep = paragraph.add_run()
    run_sep.font.name = font_name
    run_sep.font.size = Pt(size_pt)
    run_sep.font.color.rgb = color
    run_sep.bold = bold
    fld_sep = OxmlElement("w:fldChar")
    fld_sep.set(qn("w:fldCharType"), "separate")
    run_sep._r.append(fld_sep)

    run_val = paragraph.add_run("1")
    run_val.font.name = font_name
    run_val.font.size = Pt(size_pt)
    run_val.font.color.rgb = color
    run_val.bold = bold

    run_end = paragraph.add_run()
    run_end.font.name = font_name
    run_end.font.size = Pt(size_pt)
    run_end.font.color.rgb = color
    run_end.bold = bold
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    run_end._r.append(fld_end)


def configure_headers_and_footers(section, font_name: str) -> None:
    section.different_first_page_header_footer = True
    section.header_distance = Inches(0.35)
    section.footer_distance = Inches(0.35)

    hdr = section.header
    hp = hdr.paragraphs[0]
    hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    hp.paragraph_format.space_before = Pt(0)
    hp.paragraph_format.space_after = Pt(2)
    hp_pr = hp._p.get_or_add_pPr()
    hp_bdr = OxmlElement("w:pBdr")
    bot = OxmlElement("w:bottom")
    bot.set(qn("w:val"), "single")
    bot.set(qn("w:sz"), "4")
    bot.set(qn("w:space"), "2")
    bot.set(qn("w:color"), HEX_BORDER)
    hp_bdr.append(bot)
    hp_pr.append(hp_bdr)
    hrun = hp.add_run("E-Commerce Customer Behavior Analytics (Brazilian Olist 2016–2018)  |  Otabek Haydarov (Group 25-301 DA)")
    hrun.font.name = font_name
    hrun.font.size = Pt(8.0)
    hrun.font.color.rgb = RGB_MUTED

    def populate_footer(ftr) -> None:
        fp = ftr.paragraphs[0]
        fp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        fp.paragraph_format.space_before = Pt(2)
        fp.paragraph_format.space_after = Pt(0)
        fp_pr = fp._p.get_or_add_pPr()
        fp_bdr = OxmlElement("w:pBdr")
        top = OxmlElement("w:top")
        top.set(qn("w:val"), "single")
        top.set(qn("w:sz"), "4")
        top.set(qn("w:space"), "2")
        top.set(qn("w:color"), HEX_BORDER)
        fp_bdr.append(top)
        fp_pr.append(fp_bdr)

        r_left = fp.add_run("Data Analytics (Excel & Power BI)  •  Instructor: Lochinbek Uzoqov          Page ")
        r_left.font.name = font_name
        r_left.font.size = Pt(8.0)
        r_left.font.color.rgb = RGB_MUTED
        add_word_field(fp, "PAGE", font_name, 8.0, RGB_DARK, bold=True)
        r_mid = fp.add_run(" of ")
        r_mid.font.name = font_name
        r_mid.font.size = Pt(8.0)
        r_mid.font.color.rgb = RGB_MUTED
        add_word_field(fp, "NUMPAGES", font_name, 8.0, RGB_DARK, bold=True)

    populate_footer(section.first_page_footer)
    populate_footer(section.footer)


# ==============================================================================
# 4. MAIN WORD (.DOCX) BUILDER
# ==============================================================================

def build_docx(
    figures: dict[str, Path],
    body_pt: float = 9.5,
    table_pt: float = 8.2,
    code_pt: float = 7.8,
    line_spacing: float = 1.12,
    cell_pad_v: int = 34,
    fig_width_in: float = 5.95,
    erd_width_in: float = 5.85,
    margin_tb_in: float = 0.68,
    margin_lr_in: float = 0.72,
) -> None:
    font_name = "Segoe UI"
    doc = docx.Document()

    printable_w = 8.5 - 2 * margin_lr_in
    for sec in doc.sections:
        sec.page_width = Inches(8.5)
        sec.page_height = Inches(11.0)
        sec.top_margin = Inches(margin_tb_in)
        sec.bottom_margin = Inches(margin_tb_in)
        sec.left_margin = Inches(margin_lr_in)
        sec.right_margin = Inches(margin_lr_in)
        configure_headers_and_footers(sec, font_name)

    normal = doc.styles["Normal"]
    normal.font.name = font_name
    normal.font.size = Pt(body_pt)
    normal.font.color.rgb = RGB_BODY

    def add_p(text: str = "", bold_prefix: str = "", sb: float = 1.5, sa: float = 2.8, italic: bool = False, color: RGBColor | None = None, size: float | None = None, keep_next: bool = False):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(sb)
        p.paragraph_format.space_after = Pt(sa)
        p.paragraph_format.line_spacing = line_spacing
        if keep_next:
            p.paragraph_format.keep_with_next = True
            p.paragraph_format.keep_together = True
        sz = size or body_pt
        if bold_prefix:
            rp = p.add_run(bold_prefix)
            rp.bold = True
            rp.font.name = font_name
            rp.font.size = Pt(sz)
            rp.font.color.rgb = color or RGB_DARK
        if text:
            rt = p.add_run(text)
            rt.italic = italic
            rt.font.name = font_name
            rt.font.size = Pt(sz)
            rt.font.color.rgb = color or RGB_BODY
        return p

    def add_rich_bullet(segments: list[tuple[str, bool]], sb: float = 1.0, sa: float = 2.0, size: float | None = None, keep_next: bool = False):
        p = doc.add_paragraph(style="List Bullet")
        p.paragraph_format.space_before = Pt(sb)
        p.paragraph_format.space_after = Pt(sa)
        p.paragraph_format.line_spacing = max(1.06, line_spacing - 0.03)
        p.paragraph_format.keep_together = True
        if keep_next:
            p.paragraph_format.keep_with_next = True
        sz = size or (body_pt - 0.3)
        for txt, is_bold in segments:
            r = p.add_run(txt)
            r.bold = is_bold
            r.font.name = font_name
            r.font.size = Pt(sz)
            r.font.color.rgb = RGB_DARK if is_bold else RGB_BODY
        return p

    def add_bullet(bold_prefix: str, text: str, sb: float = 1.0, sa: float = 2.0, keep_next: bool = False):
        segs = []
        if bold_prefix:
            segs.append((bold_prefix, True))
        if text:
            segs.append((text, False))
        return add_rich_bullet(segs, sb=sb, sa=sa, keep_next=keep_next)

    def add_h1(text: str):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(7.5)
        p.paragraph_format.space_after = Pt(3.0)
        p.paragraph_format.keep_with_next = True
        p.paragraph_format.keep_together = True
        p_pr = p._p.get_or_add_pPr()
        p_bdr = OxmlElement("w:pBdr")
        bot = OxmlElement("w:bottom")
        bot.set(qn("w:val"), "single")
        bot.set(qn("w:sz"), "8")
        bot.set(qn("w:space"), "2")
        bot.set(qn("w:color"), HEX_NAVY)
        p_bdr.append(bot)
        p_pr.append(p_bdr)
        r = p.add_run(text)
        r.bold = True
        r.font.name = font_name
        r.font.size = Pt(body_pt + 2.5)
        r.font.color.rgb = RGB_NAVY
        return p

    def add_h2(text: str):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(5.0)
        p.paragraph_format.space_after = Pt(2.0)
        p.paragraph_format.keep_with_next = True
        p.paragraph_format.keep_together = True
        r = p.add_run(text)
        r.bold = True
        r.font.name = font_name
        r.font.size = Pt(body_pt + 0.8)
        r.font.color.rgb = RGB_ACCENT
        return p

    def add_callout(title: str, body_text: str, fill_hex: str = HEX_PALE_BLUE, left_hex: str = HEX_NAVY):
        tbl = doc.add_table(rows=1, cols=1)
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        tbl.autofit = False
        set_callout_borders(tbl, left_color=left_hex, box_color="BFDBFE" if left_hex == HEX_NAVY else "FECDD3")
        row = tbl.rows[0]
        row._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
        cell = tbl.cell(0, 0)
        cell.width = Inches(printable_w)
        set_cell_shading(cell, fill_hex)
        set_cell_margins(cell, top=42, bottom=42, left=75, right=65)
        p = cell.paragraphs[0]
        p.paragraph_format.space_before = Pt(1)
        p.paragraph_format.space_after = Pt(1)
        p.paragraph_format.line_spacing = 1.08
        rt = p.add_run(title + " ")
        rt.bold = True
        rt.font.name = font_name
        rt.font.size = Pt(body_pt - 0.3)
        rt.font.color.rgb = RGB_NAVY if left_hex == HEX_NAVY else RGB_CRIMSON
        rb = p.add_run(body_text)
        rb.font.name = font_name
        rb.font.size = Pt(body_pt - 0.4)
        rb.font.color.rgb = RGB_BODY
        sp = doc.add_paragraph()
        sp.paragraph_format.space_before = Pt(0)
        sp.paragraph_format.space_after = Pt(2.5)

    def add_code_block(code_text: str):
        tbl = doc.add_table(rows=1, cols=1)
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        tbl.autofit = False
        set_callout_borders(tbl, left_color=HEX_NAVY, box_color=HEX_BORDER)
        row = tbl.rows[0]
        row._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
        cell = tbl.cell(0, 0)
        cell.width = Inches(printable_w)
        set_cell_shading(cell, HEX_ZEBRA)
        set_cell_margins(cell, top=34, bottom=34, left=76, right=66)

        lines = code_text.splitlines()
        for idx, line in enumerate(lines):
            p = cell.paragraphs[0] if idx == 0 else cell.add_paragraph()
            if not line.strip():
                p.paragraph_format.space_before = Pt(0)
                p.paragraph_format.space_after = Pt(0)
                p.paragraph_format.line_spacing = 1.0
                r = p.add_run(" ")
                r.font.name = "Consolas"
                r.font.size = Pt(3.0)
            elif line.lstrip().startswith("//"):
                p.paragraph_format.space_before = Pt(1.0 if idx > 0 else 0)
                p.paragraph_format.space_after = Pt(0.4)
                p.paragraph_format.line_spacing = 1.06
                r = p.add_run(line)
                r.font.name = "Consolas"
                r.font.size = Pt(code_pt)
                r.bold = True
                r.font.color.rgb = RGB_NAVY
                r_fonts = r._r.get_or_add_rPr().find(qn("w:rFonts"))
                if r_fonts is not None:
                    r_fonts.set(qn("w:cs"), "Consolas")
            else:
                p.paragraph_format.space_before = Pt(0)
                p.paragraph_format.space_after = Pt(0.4)
                p.paragraph_format.line_spacing = 1.06
                r = p.add_run(line)
                r.font.name = "Consolas"
                r.font.size = Pt(code_pt)
                r.font.color.rgb = RGB_DARK
                r_fonts = r._r.get_or_add_rPr().find(qn("w:rFonts"))
                if r_fonts is not None:
                    r_fonts.set(qn("w:cs"), "Consolas")

        sp = doc.add_paragraph()
        sp.paragraph_format.space_before = Pt(0)
        sp.paragraph_format.space_after = Pt(2.5)

    def add_styled_table(headers: list[str], rows: list[list[str]], rel_widths: list[float], right_cols=None, center_cols=None, font_sz: float | None = None, mono_cols=None):
        right_cols = set(right_cols or [])
        center_cols = set(center_cols or [])
        mono_cols = set(mono_cols or [])
        tot_w = sum(rel_widths)
        col_widths = [printable_w * (w / tot_w) for w in rel_widths]
        tsz = font_sz or table_pt

        table = doc.add_table(rows=1 + len(rows), cols=len(headers))
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        table.autofit = False
        set_table_borders(table)

        all_rows = [headers] + rows
        for r_idx, row_vals in enumerate(all_rows):
            row = table.rows[r_idx]
            tr_pr = row._tr.get_or_add_trPr()
            tr_pr.append(OxmlElement("w:cantSplit"))
            if r_idx == 0:
                tr_pr.append(OxmlElement("w:tblHeader"))

            is_summary_row = (r_idx == len(all_rows) - 1) and any(
                row_vals[0].startswith(k) for k in ("Total", "Top 10", "Top 20", "Combined")
            )

            for c_idx, text in enumerate(row_vals):
                cell = row.cells[c_idx]
                cell.width = Inches(col_widths[c_idx])
                cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
                p = cell.paragraphs[0]
                p.paragraph_format.space_before = Pt(0.4)
                p.paragraph_format.space_after = Pt(0.4)
                p.paragraph_format.line_spacing = 1.04

                if c_idx in center_cols:
                    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                elif c_idx in right_cols and r_idx > 0:
                    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT

                run = p.add_run(text)
                if r_idx > 0 and not is_summary_row and c_idx in mono_cols:
                    run.font.name = "Consolas"
                    run.font.size = Pt(tsz - 0.3)
                else:
                    run.font.name = font_name
                    run.font.size = Pt(tsz)

                if r_idx == 0:
                    run.bold = True
                    run.font.color.rgb = RGB_WHITE
                    set_cell_shading(cell, HEX_NAVY)
                elif is_summary_row:
                    run.bold = True
                    run.font.color.rgb = RGB_DARK
                    set_cell_shading(cell, "DBEAFE")
                else:
                    if c_idx == 0:
                        run.bold = True
                        run.font.color.rgb = RGB_DARK
                    else:
                        run.font.color.rgb = RGB_BODY
                    if r_idx % 2 == 0:
                        set_cell_shading(cell, HEX_ZEBRA)

                set_cell_margins(cell, top=cell_pad_v, bottom=cell_pad_v, left=48, right=48)

        sp = doc.add_paragraph()
        sp.paragraph_format.space_before = Pt(0)
        sp.paragraph_format.space_after = Pt(2.5)

    def add_figure(img_path: Path, caption: str, width_in: float):
        if img_path.exists():
            p_img = doc.add_paragraph()
            p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p_img.paragraph_format.space_before = Pt(2.0)
            p_img.paragraph_format.space_after = Pt(1.5)
            p_img.paragraph_format.keep_with_next = True
            run_img = p_img.add_run()
            run_img.add_picture(str(img_path), width=Inches(min(width_in, 6.25)))
            p_cap = doc.add_paragraph()
            p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p_cap.paragraph_format.space_before = Pt(0)
            p_cap.paragraph_format.space_after = Pt(3.5)
            p_cap.paragraph_format.keep_together = True
            rc = p_cap.add_run(caption)
            rc.italic = True
            rc.font.name = font_name
            rc.font.size = Pt(body_pt - 1.1)
            rc.font.color.rgb = RGB_SLATE
        else:
            add_callout("[INSERT SCREENSHOT]", f"{img_path.name} — {caption}")

    # ==========================================================================
    # PAGE 1: COVER BANNER & ANSWER-FIRST EXECUTIVE SUMMARY
    # ==========================================================================
    banner = doc.add_table(rows=1, cols=1)
    banner.alignment = WD_TABLE_ALIGNMENT.CENTER
    banner.autofit = False
    b_cell = banner.cell(0, 0)
    b_cell.width = Inches(printable_w)
    set_cell_shading(b_cell, HEX_NAVY)
    set_cell_margins(b_cell, top=95, bottom=95, left=110, right=110)

    bp1 = b_cell.paragraphs[0]
    bp1.paragraph_format.space_before = Pt(0)
    bp1.paragraph_format.space_after = Pt(2)
    r_kicker = bp1.add_run("DATA ANALYTICS TECHNICAL REPORT  •  INDIVIDUAL PROJECT (TOPIC #2)")
    r_kicker.bold = True
    r_kicker.font.name = font_name
    r_kicker.font.size = Pt(8.5)
    r_kicker.font.color.rgb = RGBColor(0x93, 0xC5, 0xFD)

    bp2 = b_cell.add_paragraph()
    bp2.paragraph_format.space_before = Pt(1)
    bp2.paragraph_format.space_after = Pt(3)
    r_main = bp2.add_run("E-Commerce Customer Behavior Analytics")
    r_main.bold = True
    r_main.font.name = font_name
    r_main.font.size = Pt(18.5)
    r_main.font.color.rgb = RGB_WHITE

    bp3 = b_cell.add_paragraph()
    bp3.paragraph_format.space_before = Pt(0)
    bp3.paragraph_format.space_after = Pt(5)
    r_sub = bp3.add_run("Relational Data Engineering, Excel Statistical Modeling & Power BI Decision Intelligence on the Brazilian Olist Marketplace (2016–2018)")
    r_sub.font.name = font_name
    r_sub.font.size = Pt(9.8)
    r_sub.font.color.rgb = RGBColor(0xDB, 0xEA, 0xFE)

    bp4 = b_cell.add_paragraph()
    bp4.paragraph_format.space_before = Pt(2)
    bp4.paragraph_format.space_after = Pt(0)
    r_meta = bp4.add_run(
        "Author: Otabek Haydarov (Group 25-301 DA)   |   Course Instructor: Lochinbek Uzoqov   |   Date: December 14, 2026\n"
        "Course: Data Analytics (Semester 1: Excel & Microsoft Power BI, 2026–2027)   |   Submission Deadline: January 10, 2027\n"
        "Verified Artifacts: IndividualProjectExcel.xlsx  •  IndividualProject.pbix  •  Otabek_Haydarov_Ecommerce_Presentation.html  •  PostgreSQL 16"
    )
    r_meta.font.name = font_name
    r_meta.font.size = Pt(8.2)
    r_meta.font.color.rgb = RGBColor(0xE2, 0xE8, 0xF0)

    add_h1("Executive Summary — Answer-First Verdict & KPI Snapshot")
    add_callout(
        "Core Business Question & Answer-First Verdict:",
        "How do customer segments, regional supply-demand dynamics, payment financing, and delivery performance shape order value (AOV) and repeat purchases on Olist? "
        "Across 99,441 orders (96,096 unique buyers) generating R$ 15,843,553.24 in itemized revenue (R$ 16,008,872.12 checkout payments; +139.42% like-for-like Jan–Aug YoY growth), "
        "growth is overwhelmingly acquisition-driven: 96.88% (93,099) of buyers purchase only once (3.12% repeat rate), compressing CLV (R$ 164.87) near single-order AOV (R$ 159.33). "
        "Basket size is unlocked by 10-month credit card installments (R$ 415.09 avg — 3.7x 1-month checkouts), whereas customer trust is governed by logistics SLA: late deliveries (8.11%) "
        "concentrated in the North (22.59d) and Northeast (20.01d) trigger a severe -1.72 ★ rating collapse (4.29 ★ -> 2.57 ★).",
    )

    add_p("Table ES-1. Reconciled End-to-End Marketplace KPI Snapshot (2016–2018)", sb=2, sa=2, color=RGB_NAVY, size=body_pt - 0.3, keep_next=True)
    add_styled_table(
        ["KPI Metric", "Analytical Grain & Table", "Verified Value", "Reconciliation & Behavioral Context"],
        EXEC_KPI_ROWS,
        rel_widths=[1.45, 1.35, 1.25, 2.95],
    )

    add_p("", bold_prefix="Top 3 Strategic Priorities & Primary Business Recommendation:", sb=2, sa=1.5, keep_next=True)
    add_bullet(
        "1. Retention Over Pure Acquisition (CRM Priority #1): ",
        "Deploy an automated Day-30 Post-Delivery Replenishment & Split-Voucher Loop anchored on consumable leaders Health & Beauty (R$ 1,441.2K) and Bed Bath Table (R$ 1,241.7K) to double repeat buyers from 3.12% to 6.0%+ (+R$ 478K+ incremental organic revenue).",
    )
    add_bullet(
        "2. Regional 3PL De-Bottlenecking (Operations Priority #2): ",
        "Correct the Southeast seller skew (73.89% of sellers vs. 1.81% in Northeast and 0.16% in North) via regional cross-docking hubs in Bahia/Pernambuco to cut North/Northeast transit under 14 days and eliminate the -1.72 ★ late-delivery satisfaction penalty.",
    )
    add_bullet(
        "3. Checkout Financing & Dayparted Marketing (Growth Priority #3): ",
        "Surface 6–10 month installment prompts on carts >= R$ 200 (lifting AOV toward R$ 180+), preserve seamless Voucher + Credit Card split checkout (79.3% of voucher rows), and concentrate promotional pushes in the 12:00–05:59 window (77.64% of purchases; Afternoon peak ~6,394 orders/hr).",
    )

    doc.add_page_break()

    # ==========================================================================
    # SECTION 1 & SECTION 2 (PAGES 2–3)
    # ==========================================================================
    add_h1("1. Project Overview & Syllabus Execution Roadmap")
    add_p(
        "This technical report documents the complete analytical lifecycle for Topic #2 (E-Commerce Customer Behavior Analytics), integrating PostgreSQL relational governance, Python and OpenRefine data cleaning, Microsoft Excel Power Query/Power Pivot statistical modeling, and a 4-page interactive Microsoft Power BI report."
    )

    add_h2("1.1. Analytical Scope, Finalized KPI Answer & Reproducibility Standards")
    add_bullet(
        "Core Research Objective: ",
        "Quantify customer purchasing behavior across buyer retention cohorts (customer_unique_id), 27 states and 5 IBGE macro-regions, 72 English product categories, multi-tender payment/installment structures, and carrier SLA compliance across 1,550,922 raw relational records.",
    )
    add_bullet(
        "Finalized Executive KPI Verdict: ",
        "Olist scaled monthly itemized revenue 8.6x to a Nov 2017 Black Friday peak of R$ 1,179,144 (+139.42% fair Jan–Aug YoY growth; 97.02% order completion), achieving R$ 15,843,553.24 gross itemized revenue (AOV R$ 159.33 across all 99,441 orders; R$ 160.58 across 98,666 itemized orders). Converting one-time buyers (96.88%) via Day-30 replenishment incentives while cutting North/Northeast delivery delays (<14 days) represents the highest-ROI path to sustainable growth.",
    )

    add_h2("1.2. Weighted Project Execution Plan (Syllabus Section 6 Rubric Alignment — 100 Points)")
    add_styled_table(
        ["Curriculum Stage", "Stack & Tooling", "Verified Deliverables (Syllabus Sections 4–6)", "Rubric Weight"],
        ROADMAP_ROWS,
        rel_widths=[1.45, 1.35, 3.55, 0.65],
        center_cols=[3],
    )

    add_h1("2. Dataset Scope, Relational Architecture & Metric Definitions")
    add_p(
        "All metrics and data grains are formally defined below prior to calculation to ensure 100% numeric parity across PostgreSQL, Excel worksheets, Power BI DAX cards, and the 20-slide defense presentation."
    )

    add_h2("2.1. Open Data Source, Licensing & Worksheet Scale Strategy")
    add_bullet(
        "Official Source & License: ",
        "Brazilian E-Commerce Public Dataset by Olist (https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce), licensed under CC BY-NC-SA 4.0. All personal, order, and merchant IDs are anonymized as 32-character hexadecimal hashes.",
    )
    add_bullet(
        "Hybrid Excel + Power BI Partition Strategy: ",
        "The 9 raw CSVs contain 1,550,922 rows (~120.3 MB). Because olist_geolocation_dataset.csv alone holds 1,000,163 rows (approaching Excel's 1,048,576-row grid ceiling), the 4 core transactional tables (415,418 rows) are modeled in Excel Power Pivot, while all 9 tables + spatial centroids are integrated in Power BI.",
    )

    add_h2("2.2. Raw 9-Table Inventory, Primary Keys & Entity-Relationship Architecture")
    add_styled_table(
        ["Raw CSV File", "Model Role", "Exact Data Grain (Primary Key)", "Raw Rows", "Cols", "Raw Nulls", "Cleaned Dups"],
        TABLE_INVENTORY_ROWS,
        rel_widths=[1.72, 0.85, 2.08, 0.65, 0.38, 0.64, 0.68],
        right_cols=[3, 5, 6],
        center_cols=[4],
    )
    add_p(
        "*Note: olist_geolocation_dataset contains 261,831 exact raw duplicates plus 17,849 diacritic/casing duplicates consolidated after Unicode NFKD Title Case normalization (279,680 total duplicates removed).",
        italic=True,
        size=body_pt - 1.1,
        color=RGB_SLATE,
        sb=0,
        sa=2,
    )

    add_figure(
        figures["fig1_erd"],
        "Figure 1. Nine-Table Relational Entity-Relationship Diagram (ERD) verified in PostgreSQL and dbdiagram.io, illustrating Fact/Dimension cardinalities and 5-digit VARCHAR(5) postal prefix bridges.",
        width_in=erd_width_in,
    )

    add_h2("2.3. Five Baseline Data-Quality Issue Classes Identified Before Cleaning")
    add_styled_table(
        ["#", "Data-Quality Issue Class", "Affected Table(s)", "Raw Scope", "Engineered Resolution"],
        DQ_ISSUES_ROWS,
        rel_widths=[0.28, 1.42, 1.35, 1.65, 2.30],
        center_cols=[0],
    )

    add_h2("2.4. Core Metric Definitions & Cross-Table Reconciliation Rules")
    add_styled_table(
        ["Metric Name", "Domain", "Exact Mathematical / Relational Definition"],
        METRICS_ROWS,
        rel_widths=[1.65, 0.75, 4.60],
        center_cols=[1],
    )
    add_callout(
        "Totals & Precision Reconciliation Governance:",
        "(1) Payment vs. Itemized Revenue Variance: order_payments totals R$ 16,008,872.12 (103,886 rows; 99,440 paid orders) whereas order_items totals R$ 15,843,553.24 (112,650 items; 98,666 itemized orders). The exact R$ 165,318.88 (1.03%) difference stems from 775 paid orders that were Canceled or Unavailable prior to item shipment. "
        "(2) Timestamp Delta vs. Calendar-Day SLA: Exact timestamp subtraction yields 12.56 avg delivery days and 91.89% On-Time SLA (88,649 / 96,476), whereas Power BI's integer DATEDIFF(..., DAY) boundary evaluates calendar days (12.50 days / ~93% On-Time).",
    )

    # ==========================================================================
    # SECTION 3: DATA GOVERNANCE, CLEANING LOG & VALIDATION (PAGES 4–6)
    # ==========================================================================
    add_h1("3. Data Governance, Cleaning Log & Row Bridge Validation")
    add_p(
        "To guarantee zero destructive data loss and complete auditability, an immutable three-tier storage architecture was deployed prior to running modular Python scripts (data_cleaning/01..08) and interactive OpenRefine transformations."
    )

    add_h2("3.1. Three-Tier Data Governance & Dual PostgreSQL Architecture")
    add_styled_table(
        ["Governance Tier", "Database / Artifact", "Mutability & Audit Role", "Verified Scope"],
        GOVERNANCE_ROWS,
        rel_widths=[1.35, 1.75, 2.65, 1.25],
    )
    add_bullet(
        "DDL Enforcement & Bulk Ingestion (create_tables.sql, load_data.py): ",
        "Tables were created in strict FK dependency order with B-Tree indexes and VARCHAR(5) postal code types, streamed via PostgreSQL COPY FROM STDIN, and cloned via pg_dump into brazilian_ecommerce_backup (1,550,922 exact baseline rows).",
    )

    add_h2("3.2. Customers & Sellers Cleaning, Leading-Zero CEP Preservation & IBGE Enrichment")
    add_styled_table(
        ["Customer Pipeline Step", "Script / Layer", "Transformation & Validation Logic", "Verified Outcome"],
        CUSTOMERS_CLEAN_ROWS,
        rel_widths=[1.65, 1.35, 2.60, 1.40],
    )
    add_p(
        "In olist_sellers_dataset (3,095 rows; 04_clean_sellers.py), 1,027 postal prefixes starting with '0' (33.18%) were protected via .str.zfill(5), and OpenRefine Key Collision (fingerprint) clustering consolidated noisy merchant city spellings from 611 down to 574 canonical ASCII Title Case names. All 27 states across customers and sellers were mapped to Brazil's 5 official IBGE macro-regions:"
    )
    add_code_block(GREL_REGION_CODE)
    add_styled_table(
        ["IBGE Macro-Region", "Constituent States (27 UF)", "Customer Orders (%)", "Active Sellers (%)", "Itemized Revenue (%)"],
        IBGE_REGION_ROWS,
        rel_widths=[1.15, 1.95, 1.25, 1.20, 1.45],
        right_cols=[2, 3, 4],
    )

    add_h2("3.3. Geolocation Bounding-Box Filtering, Deduplication & 19,011-ZIP Centroid Bridge")
    add_styled_table(
        ["Geolocation Pipeline Stage", "Row Count", "Row Delta", "Spatial Validation & Aggregation Logic (03_clean_geolocation.py)"],
        GEO_BRIDGE_ROWS,
        rel_widths=[1.75, 0.85, 0.80, 3.60],
        right_cols=[1, 2],
    )

    add_h2("3.4. Products, Category Translation Lookup (71 -> 72) & Order Reviews Text Imputation")
    add_styled_table(
        ["Target Table / Column Group", "Record Scope", "Null Bridge", "OpenRefine GREL & Referential Integrity Rule"],
        PRODUCTS_CLEAN_ROWS,
        rel_widths=[1.85, 0.90, 0.75, 3.50],
        center_cols=[1, 2],
    )
    add_code_block(GREL_PRODUCTS_REVIEWS_CODE)
    add_bullet(
        "Referential & Slicer Integrity (05_clean_products.py, 06_clean_reviews.py): ",
        "Imputing 610 blank product categories to 'other' (paired with a 72nd translation row 'other / not specified') prevented foreign-key orphaning across 1,604 order_items in 1,452 orders. In order_reviews (99,224 rows), trimming whitespace and imputing 87,656 blank titles and 58,247 blank comments to 'No Review' eliminated (Blank) BI slicers while retaining 100% of 1–5 star ratings.",
    )

    add_h2("3.5. Master Row Bridge & Deterministic Pipeline Execution Order")
    add_styled_table(
        ["Relational Table", "Raw Rows", "Removed / Added", "Clean Rows", "Final Nulls", "Primary ETL Script & Tooling"],
        ROW_BRIDGE_ROWS,
        rel_widths=[1.12, 0.68, 1.22, 1.05, 0.73, 2.20],
        right_cols=[1, 3, 4],
    )
    add_p(
        "Deterministic Rerun Sequence: (1) psql -f create_tables.sql -> (2) python load_data.py -> (3) pg_dump backup -> (4) python data_cleaning/01..08_*.py + OpenRefine facet verification -> (5) python export_cleaned_dataset.py -> (6) Refresh Excel Power Query & Power BI.",
        size=body_pt - 0.5,
        color=RGB_SLATE,
    )

    # ==========================================================================
    # SECTION 4: EXCEL POWER QUERY TRANSFORMATIONS & DATA MODEL (PAGES 7–8)
    # ==========================================================================
    add_h1("4. Excel Power Query ETL Transformations & Power Pivot Data Model")
    add_p(
        "Inside IndividualProjectExcel.xlsx, transactional tables were transformed via Power Query Editor (12 documented Applied Steps on olist_orders_dataset, exceeding the 8-step syllabus requirement) and modeled in Excel Power Pivot."
    )

    add_h2("4.1. Order Payments Localization, Boleto Context & Multi-Tender Indicator (103,886 Rows)")
    add_code_block(PQ_PAYMENTS_CODE)
    add_styled_table(
        ["Standardized Payment Channel", "Transactions (%)", "Checkout Value (%)", "Single vs. Split Breakdown", "Brazilian Market Role"],
        PAYMENTS_PQ_ROWS,
        rel_widths=[1.50, 1.05, 1.30, 1.35, 1.80],
        right_cols=[1, 2],
    )
    add_bullet(
        "Socio-Economic Role of Boleto Bancário: ",
        "Regulated by BACEN and FEBRABAN, Boleto generates a 44-digit barcoded payment slip payable in cash or bank debit across 13,000+ lottery agencies (Casas Lotéricas), post offices, supermarkets, and mobile apps—serving unbanked shoppers and fraud-cautious B2B/B2C buyers (19.04% of transactions; R$ 2.87M). Localizing boleto -> Boleto (Bank Slip) removes regional ambiguity.",
    )

    add_h2("4.2. Twelve-Step Order Lifecycle ETL, status_group M-Code & Null Preservation (99,441 Rows)")
    add_styled_table(
        ["Applied Step(s)", "Target Column(s)", "Power Query UI Operation & M Function", "Verified Audit Output"],
        ORDERS_PQ_STEPS_ROWS,
        rel_widths=[1.35, 1.15, 2.90, 1.60],
    )
    add_code_block(PQ_ORDERS_TYPES_CODE)
    add_code_block(PQ_ORDERS_STATUS_CODE)
    add_bullet(
        "Why 4,908 Lifecycle Nulls Are Intentionally Preserved: ",
        "Undelivered orders legitimately lack order_delivered_customer_date (2,965 nulls), order_delivered_carrier_date (1,783), or order_approved_at (160). Imputing sentinel dates (e.g., 1900-01-01) would corrupt delivery lead-time averages; preserving native nulls ensures SLA metrics evaluate strictly across completed deliveries.",
    )

    add_h2("4.3. Structured Excel Feature Engineering & Timestamp Governance Across Tables")
    add_styled_table(
        ["Workbook Table", "Derived Column", "Source Column & Grain", "Verified Analytical Output"],
        EXCEL_DERIVED_COLS_ROWS,
        rel_widths=[1.55, 1.25, 1.45, 2.75],
    )
    add_code_block(EXCEL_PAYMENTS_FORMULA_CODE)
    add_code_block(EXCEL_ORDERS_FORMULA_CODE)
    add_code_block(EXCEL_ITEMS_FORMULAS_CODE)
    add_callout(
        "Timestamp Governance — Seller Dispatch SLA vs. Customer Purchase Behavior:",
        "In olist_order_items_dataset, shipping_limit_date (decomposed via INT, MOD, HOUR, and IFS into shipping_date, shipping_time, and operational time_of_day) represents the seller's contractual carrier handoff deadline. "
        "All customer behavioral shopping time-of-day analytics (Section 5.3 & Presentation Slide 17) strictly evaluate olist_orders_dataset[order_purchase_timestamp] via purchase_time_of_day.",
    )

    add_h2("4.4. Four-Table Excel Power Pivot Data Model (415,418 Combined Rows)")
    add_styled_table(
        ["Foreign Key Table (Column)", "Primary Lookup Table (Key)", "Cardinality", "Relational Justification in xVelocity Engine"],
        EXCEL_MODEL_REL_ROWS,
        rel_widths=[1.80, 1.75, 0.95, 2.50],
        center_cols=[2],
    )
    add_p(
        "Linking orders (99,441), order_items (112,650), order_payments (103,886), and customers (99,441) inside Power Pivot compresses memory >80% versus flat VLOOKUP sheets and prevents M:N duplication between multi-item and split-payment orders.",
        size=body_pt - 0.3,
    )

    # ==========================================================================
    # SECTION 5: EXCEL STATISTICAL & BEHAVIORAL ANALYSIS (PAGES 9–10)
    # ==========================================================================
    add_h1("5. Excel Descriptive Statistics, Outlier Audit & Behavioral Analysis")
    add_p(
        "Using dedicated analytical worksheets in IndividualProjectExcel.xlsx (order_items_analys, Top 20 Sells, and PivotChart&Table), parametric/non-parametric distributions, B2B anomalies, checkout timing, and payment splits were quantified."
    )

    add_h2("5.1. Line-Item Descriptive Statistics, Skewness & Tukey IQR Outlier Audit (N = 112,650)")
    add_styled_table(
        ["Statistical Measure (order_items_analys)", "Excel Function", "Item Price", "Freight Value", "Line Total Price"],
        DESC_STATS_ROWS,
        rel_widths=[1.95, 1.45, 1.18, 1.22, 1.20],
        right_cols=[2, 3, 4],
    )
    add_p(
        "*Note: Minor Q3/IQR decimal differences (e.g., Freight Q3 R$ 21.15 via Excel QUARTILE.INC vs. R$ 21.18 via continuous quantile interpolation) leave outlier classifications unchanged: Freight exhibits 11,613 upper outliers (10.31%, heavy interstate furniture/appliances >R$ 33.26) plus 521 lower outliers (0.46%, free-shipping orders <R$ 0.98), totaling 12,134 (10.77%) overall IQR outliers. Because Total Price is heavily right-skewed (Skewness = 7.69, Kurtosis = 115.01), the mean (R$ 140.64) sits +52.34% above the median (R$ 92.32); all upper outliers represent legitimate high-ticket transactions and were retained.",
        italic=True,
        size=body_pt - 1.0,
        color=RGB_SLATE,
    )

    add_h2("5.2. Seven Verified Excel Formula Combinations & Top 20 High-Value Orders (Top 20 Sells)")
    add_styled_table(
        ["Formula Combination", "Worksheet Range", "Exact Workbook Formula Syntax", "Verified Analytical Output"],
        EXCEL_FORMULAS_ROWS,
        rel_widths=[1.25, 1.05, 2.45, 2.25],
    )
    add_styled_table(
        ["Rank", "Order ID (32-char Hash)", "Macro-Region", "Payment Method", "Items", "Item Price Sum", "Freight Sum", "Checkout Total"],
        TOP5_ORDERS_ROWS,
        rel_widths=[0.46, 2.22, 0.86, 0.96, 0.38, 0.72, 0.66, 0.74],
        right_cols=[4, 5, 6, 7],
        center_cols=[0],
        font_sz=table_pt - 0.4,
        mono_cols=[1],
    )

    add_h2("5.3. Customer Purchase Time-of-Day, Multi-Tender Splits & Category Pareto Portfolio")
    add_styled_table(
        ["Purchase Window (Chronological)", "Clock Interval", "Orders", "Share %", "Hourly Velocity", "Behavioral & Marketing Interpretation"],
        TIME_OF_DAY_ROWS,
        rel_widths=[1.35, 1.10, 0.65, 0.60, 1.05, 2.25],
        right_cols=[2, 3],
    )

    add_figure(
        figures["fig2_excel"],
        "Figure 2. Excel Behavioral PivotChart Visuals: (A) Chronological Customer Order Volume by Purchase Time of Day (orders.order_purchase_timestamp, N = 99,441) and (B) Single vs. Split Payment Transactions by Channel (order_payments, N = 103,886).",
        width_in=fig_width_in,
    )

    add_p("Table 5.5. Top 10 Product Categories Pareto Portfolio (72 English Categories, N = 112,650 Sold Items)", sb=1.5, sa=1.5, color=RGB_NAVY, size=body_pt - 0.3, keep_next=True)
    add_styled_table(
        ["#", "English Category (Raw Key)", "Items", "Orders", "Net Product Rev", "Freight Value", "Gross Revenue", "Share", "Cum. %"],
        CATEGORY_PARETO_ROWS,
        rel_widths=[0.35, 1.75, 0.55, 0.55, 0.98, 0.88, 1.00, 0.47, 0.47],
        right_cols=[2, 3, 4, 5, 6, 7, 8],
        center_cols=[0],
        font_sz=table_pt - 0.4,
    )

    # ==========================================================================
    # SECTION 6: POWER BI STAR SCHEMA, DAX & 4-PAGE DASHBOARD (PAGES 11–13)
    # ==========================================================================
    add_h1("6. Power BI Star Schema, DAX Engineering & 4-Page Interactive Report")
    add_p(
        "In IndividualProject.pbix, all 9 cleaned PostgreSQL tables (127.0.0.1:5432/brazilian_ecommerce) were integrated with a dedicated Dim_Calendar table and _Measures repository into a unified 1:* Star Schema powering four 1920x1080 interactive report pages."
    )

    add_h2("6.1. Relational Star Schema Architecture & Cross-Filter Governance")
    add_styled_table(
        ["Many / Foreign Side", "One / Primary Side", "Cardinality", "Filter Dir.", "Star Schema Analytical Role"],
        PBI_REL_ROWS,
        rel_widths=[1.60, 1.65, 0.95, 0.65, 2.15],
        center_cols=[2, 3],
    )

    add_h2("6.2. Verified DAX Measure & Calculated Column Catalog (13 Core Expressions)")
    add_styled_table(
        ["DAX Measure / Column", "Model Container", "Verified Result", "Formula Logic & Filter-Context Purpose"],
        DAX_CATALOG_ROWS,
        rel_widths=[1.45, 1.15, 1.05, 3.35],
        right_cols=[2],
    )
    add_code_block(DAX_CODE_BLOCK_1)
    add_code_block(DAX_CODE_BLOCK_2)

    add_h2("6.3. Executive Monochrome-Blue Theme, Navigation UX & 4-Page Dashboard Breakdown")
    add_p(
        "All four pages share a cohesive 1920x1080 canvasLight executive layout: a top-left rounded-pill Page Navigator (#1E3A8A active state, #DBEAFE hover), a 4-card 40pt KPI header strip, sequential navy-to-sky data encodings (#1E3A8A -> #3B82F6 -> #93C5FD -> #CBD5E1) reserving crimson (#E11D48) strictly for SLA breaches and churn alerts, and a clean Jan 2017 – Aug 2018 temporal filter window."
    )
    add_styled_table(
        ["Power BI Report Page", "KPI Strip & Interactive Visual Architecture", "Primary Decision-Making Insight Delivered"],
        PBI_PAGES_ROWS,
        rel_widths=[1.30, 3.10, 2.60],
    )

    add_figure(
        figures["fig3_pbi12"],
        "Figure 3. Power BI Pages 1 & 2 Core Visuals: (A) Monthly Gross Revenue Trend (Jan 2017–Aug 2018) highlighting the R$ 1,179.1K Black Friday peak and +139.42% Jan–Aug YoY growth; (B) Top 10 Brazilian States led by São Paulo (37.38% / R$ 5.92M).",
        width_in=fig_width_in,
    )
    add_figure(
        figures["fig4_pbi34"],
        "Figure 4. Power BI Pages 3 & 4 Core Visuals: (A) Installment Payment Transactions vs. Avg Ticket (10-month R$ 415.09 = 3.7x 1-month R$ 112.42); (B) Regional Delivery Days isolating North (22.59d) & Northeast (20.01d) delays and the -1.72 ★ late review penalty.",
        width_in=fig_width_in,
    )

    add_h2("6.4. Power BI Data-Debugging & Visual Engineering Remediation Log")
    add_styled_table(
        ["Diagnostic Issue Encountered", "Technical Root Cause", "Engineering Fix Applied in Power BI", "Verified Post-Fix Result"],
        PBI_DEBUG_ROWS,
        rel_widths=[1.40, 1.65, 2.15, 1.80],
    )

    # ==========================================================================
    # SECTION 7 & SECTION 8: FINDINGS & STRATEGIC RECOMMENDATIONS (PAGES 14–15)
    # ==========================================================================
    add_h1("7. Tested Hypotheses & Eleven Evidence-Backed Analytical Findings")
    add_p(
        "Prior to formulating business recommendations, five core behavioral and operational hypotheses were formally tested against reconciled SQL, Excel, and Power BI metrics, yielding eleven quantified findings."
    )

    add_h2("7.1. Formal Hypothesis Testing Summary")
    add_styled_table(
        ["ID", "Analytical Hypothesis Tested", "Empirical Evidence & Reconciled Metrics", "Verdict"],
        HYPOTHESES_ROWS,
        rel_widths=[0.42, 2.05, 3.28, 1.25],
        center_cols=[0],
    )

    add_h2("7.2. Eleven Evidence-Backed Analytical Findings (F-01 through F-11)")
    for f_title, f_scope, f_evid, f_impl in FINDINGS_LIST:
        p_ft = doc.add_paragraph()
        p_ft.paragraph_format.space_before = Pt(3.8)
        p_ft.paragraph_format.space_after = Pt(1.0)
        p_ft.paragraph_format.keep_with_next = True
        p_ft.paragraph_format.keep_together = True
        rt = p_ft.add_run(f_title)
        rt.bold = True
        rt.font.name = font_name
        rt.font.size = Pt(body_pt)
        rt.font.color.rgb = RGB_NAVY

        def clean_md(s: str) -> list[tuple[str, bool]]:
            s_clean = s.replace("`", "")
            parts = s_clean.split("**")
            segs = []
            for idx, chunk in enumerate(parts):
                if chunk:
                    segs.append((chunk, idx % 2 == 1))
            return segs

        add_rich_bullet([("Metric & Scope: ", True)] + clean_md(f_scope), sb=0.5, sa=1.0, keep_next=True)
        add_rich_bullet([("Evidence: ", True)] + clean_md(f_evid), sb=0.5, sa=1.0, keep_next=True)
        add_rich_bullet([("Business Implication: ", True)] + clean_md(f_impl), sb=0.5, sa=2.0)

    add_h1("8. Strategic Recommendations & Quantified Action Plan")
    add_p(
        "Each recommendation below links directly to verified empirical bottlenecks in Sections 5–7 and defines a concrete operational owner, execution horizon, quantified target KPI, and risk mitigation guardrail."
    )
    add_styled_table(
        ["Strategic Action", "Empirical Evidence Grounding", "Owner & Timeline", "Quantified Target KPI", "Key Risk & Mitigation"],
        RECOMMENDATIONS_ROWS,
        rel_widths=[1.30, 1.55, 0.95, 1.35, 1.85],
        font_sz=table_pt - 0.2,
    )

    # ==========================================================================
    # SECTION 9: PARITY AUDIT, LIMITATIONS & AI DISCLOSURE (PAGE 16)
    # ==========================================================================
    add_h1("9. Cross-Artifact Alignment, Limitations, Next Steps & AI Disclosure")
    add_p(
        "This closing section audits numeric parity across all submitted project deliverables, documents methodological dataset constraints, outlines technical next steps, and provides a consolidated AI Usage Disclosure under Syllabus Section 7."
    )

    add_h2("9.1. Cross-Artifact Numeric Parity Matrix (PostgreSQL vs. Excel vs. Power BI vs. 20-Slide HTML)")
    add_styled_table(
        ["Core Metric", "PostgreSQL / Clean CSV", "IndividualProjectExcel.xlsx", "IndividualProject.pbix", "20-Slide HTML Presentation"],
        PARITY_AUDIT_ROWS,
        rel_widths=[1.25, 1.35, 1.45, 1.45, 1.50],
        font_sz=table_pt - 0.3,
    )

    add_h2("9.2. Methodological Limitations & Concrete Analytical Next Steps")
    add_bullet(
        "Limitation 1 — Right-Censored 2018 Observation Window: ",
        "Public Olist records taper off after August 2018 (sparse Sep–Oct 2018 trailing rows), preventing Q4 2018 Black Friday measurement and requiring like-for-like Jan–Aug YoY normalization (+139.42%) rather than naive full-year totals.",
    )
    add_bullet(
        "Limitation 2 — Anonymized Hashes & Missing Margin/CAC Attributes: ",
        "32-character hash anonymization omits buyer demographics (age, gender, income) and acquisition channel costs (CAC), while order_items records gross GMV without seller COGS or Olist take-rate net margin.",
    )
    add_bullet(
        "Limitation 3 — Calendar-Day vs. Exact-Timestamp SLA Boundary: ",
        "Power BI's integer DATEDIFF(..., DAY) measures calendar-day boundaries (12.50d / ~93% SLA), whereas exact timestamp deltas yield 12.56d / 91.89% SLA; both are explicitly reconciled across project artifacts.",
    )
    add_bullet(
        "Next Steps (Phase 2 Roadmap): ",
        "(1) Build Python/PostgreSQL RFM & survival-cohort models to score 30/60/90-day repurchase propensity; (2) Join product physical weight/volume (products) against regional freight outliers (10.77%) to optimize 3PL shipping rate cards; (3) Automate incremental PostgreSQL -> Power BI Service scheduled refresh.",
    )

    add_h2("9.3. Consolidated AI Usage Disclosure Log (Syllabus Section 7 Academic Integrity)")
    add_styled_table(
        ["Project Stage", "AI Tool", "Prompt / Assistance Scope", "Independent Human Verification & Modifications"],
        AI_DISCLOSURE_ROWS,
        rel_widths=[1.25, 0.85, 2.35, 2.55],
        font_sz=table_pt - 0.2,
    )
    add_p(
        "Oral Defense Attestation: All SQL DDL/queries, Python/OpenRefine scripts, Excel formulas, Power Query M expressions, and Power BI DAX measures were independently executed, cross-checked, and prepared for live oral defense by Otabek Haydarov.",
        italic=True,
        size=body_pt - 0.7,
        color=RGB_SLATE,
    )

    doc.save(OUT_DOCX_PRIMARY)
    shutil.copy2(OUT_DOCX_PRIMARY, OUT_DOCX_ALIAS)
    for target in SYNC_DOCX_TARGETS:
        if target.parent.exists():
            shutil.copy2(OUT_DOCX_PRIMARY, target)


# ==============================================================================
# 5. CONCISE MARKDOWN MIRROR BUILDER
# ==============================================================================

def build_markdown_mirror() -> None:
    md_lines = [
        "# E-Commerce Customer Behavior Analytics — Final Technical Report",
        "",
        "**Author:** Otabek Haydarov (Group 25-301 DA) | **Instructor:** Lochinbek Uzoqov  ",
        "**Course:** Data Analytics (Semester 1: Excel & Microsoft Power BI, 2026–2027) | **Topic #2**  ",
        "**Date:** December 14, 2026 | **Artifacts:** `Project_Documentation_Final.docx`, `IndividualProjectExcel.xlsx`, `IndividualProject.pbix`, `Otabek_Haydarov_Ecommerce_Presentation.html`",
        "",
        "---",
        "",
        "## Executive Summary (Answer-First)",
        "Across **99,441 orders** (**96,096 unique buyers**) generating **R\\$ 15,843,553.24** in itemized gross revenue (**R\\$ 16,008,872.12** checkout payments; **+139.42%** like-for-like Jan–Aug YoY growth; **97.02%** completed), growth is acquisition-driven: **96.88% (93,099)** of customers buy only once (**3.12%** repeat rate), keeping CLV (**R\\$ 164.87**) near all-order AOV (**R\\$ 159.33**; **R\\$ 160.58** across `98,666` itemized orders). Basket size scales **3.7x** via 10-month installments (**R\\$ 415.09** across `5,328` payment transactions vs. **R\\$ 112.42** across `52,546` 1-month transactions), while late deliveries (**8.11%**) concentrated in the North (**22.59d**) and Northeast (**20.01d**) trigger a **-1.72 ★** review collapse (**4.29 ★ -> 2.57 ★**).",
        "",
        "| KPI Metric | Grain & Source | Verified Value | Context |",
        "| :--- | :--- | :--- | :--- |",
    ]
    for r in EXEC_KPI_ROWS:
        md_lines.append(f"| **{r[0]}** | `{r[1]}` | **{r[2].replace('$', '\\$')}** | {r[3].replace('$', '\\$')} |")

    md_lines.extend([
        "",
        "## Eleven Evidence-Backed Analytical Findings (Section 7)",
        "",
    ])
    for f_title, f_scope, f_evid, f_impl in FINDINGS_LIST:
        md_lines.append(f"### {f_title.replace('$', '\\$')}")
        md_lines.append(f"- **Metric & Scope:** {f_scope.replace('$', '\\$')}")
        md_lines.append(f"- **Evidence:** {f_evid.replace('$', '\\$')}")
        md_lines.append(f"- **Business Implication:** {f_impl.replace('$', '\\$')}")
        md_lines.append("")

    md_lines.extend([
        "## Five Quantified Strategic Recommendations (Section 8)",
        "",
        "| Action | Evidence | Owner & Timeline | Target KPI | Risk & Mitigation |",
        "| :--- | :--- | :--- | :--- | :--- |",
    ])
    for r in RECOMMENDATIONS_ROWS:
        md_lines.append("| " + " | ".join(c.replace("$", "\\$") for c in r) + " |")

    md_lines.extend([
        "",
        "## Consolidated AI Usage Disclosure (Section 9.3)",
        "",
        "| Stage | AI Tool | Prompt / Task | Human Verification |",
        "| :--- | :--- | :--- | :--- |",
    ])
    for r in AI_DISCLOSURE_ROWS:
        md_lines.append(f"| **{r[0]}** | {r[1]} | {r[2]} | {r[3]} |")

    OUT_MD_PRIMARY.write_text("\n".join(md_lines) + "\n", encoding="utf-8")
    if SYNC_MD_TARGET.parent.exists():
        shutil.copy2(OUT_MD_PRIMARY, SYNC_MD_TARGET)


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser(description="Build 15-16 page Project_Documentation_Final.docx")
    ap.add_argument("--body-pt", type=float, default=8.7)
    ap.add_argument("--table-pt", type=float, default=7.5)
    ap.add_argument("--code-pt", type=float, default=7.5)
    ap.add_argument("--line-spacing", type=float, default=1.03)
    ap.add_argument("--cell-pad", type=int, default=16)
    ap.add_argument("--fig-width", type=float, default=5.05)
    ap.add_argument("--erd-width", type=float, default=4.85)
    ap.add_argument("--margin-tb", type=float, default=0.53)
    ap.add_argument("--margin-lr", type=float, default=0.62)
    return ap.parse_args()


def main() -> None:
    args = parse_args()
    figs = generate_figures()
    build_docx(
        figures=figs,
        body_pt=args.body_pt,
        table_pt=args.table_pt,
        code_pt=args.code_pt,
        line_spacing=args.line_spacing,
        cell_pad_v=args.cell_pad,
        fig_width_in=args.fig_width,
        erd_width_in=args.erd_width,
        margin_tb_in=args.margin_tb,
        margin_lr_in=args.margin_lr,
    )
    build_markdown_mirror()
    print(f"Built DOCX: {OUT_DOCX_PRIMARY} ({OUT_DOCX_PRIMARY.stat().st_size:,} bytes)")
    print(f"Built MD:   {OUT_MD_PRIMARY} ({OUT_MD_PRIMARY.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()

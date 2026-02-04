# report.py

import os
import argparse
from datetime import datetime

import pandas as pd
import matplotlib.pyplot as plt
from fpdf import FPDF

from config import COMPANY_NAME, PRIMARY_COLOR, LOGO_PATH


# ---------------------------
# CLI ARGUMENTS
# ---------------------------
def get_arguments():
    parser = argparse.ArgumentParser(description="Monthly Sales Report Generator")
    parser.add_argument("--month", required=True, help="Month (MM)")
    parser.add_argument("--year", default="2025", help="Year (YYYY)")
    return parser.parse_args()


# ---------------------------
# PATHS
# ---------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(BASE_DIR, "data", "monthly_sales.xlsx")


def create_output_folder(year, month):
    folder = os.path.join(BASE_DIR, "output", f"{year}_{month}")
    os.makedirs(folder, exist_ok=True)
    return folder


# ---------------------------
# DATA CLEANING
# ---------------------------
def load_and_clean_data(file_path):
    df = pd.read_excel(file_path)

    df.dropna(how="all", inplace=True)
    df.drop_duplicates(inplace=True)

    df["product"] = df["product"].astype(str).str.strip().str.title()
    df["sales_amount"].fillna(0, inplace=True)
    df["date"] = pd.to_datetime(df["date"], errors="coerce")

    return df


# ---------------------------
# ANALYSIS
# ---------------------------
def analyze_sales(df):
    total_sales = df["sales_amount"].sum()

    top_products = (
        df.groupby("product")["sales_amount"]
        .sum()
        .sort_values(ascending=False)
        .head(5)
        .reset_index()
    )

    return total_sales, top_products


# ---------------------------
# CHART
# ---------------------------
def generate_sales_chart(top_products, output_path):
    plt.figure(figsize=(8, 5))
    plt.bar(top_products["product"], top_products["sales_amount"])
    plt.title("Top Selling Products")
    plt.xlabel("Product")
    plt.ylabel("Total Sales")
    plt.xticks(rotation=30)
    plt.tight_layout()
    plt.savefig(output_path)
    plt.close()


# ---------------------------
# PDF
# ---------------------------
class CorporatePDF(FPDF):
    def header(self):
        self.set_fill_color(*PRIMARY_COLOR)
        self.rect(0, 0, 210, 20, "F")

        if os.path.exists(LOGO_PATH):
            self.image(LOGO_PATH, 10, 5, 20)

        self.set_text_color(255, 255, 255)
        self.set_font("Arial", "B", 15)
        self.cell(0, 15, COMPANY_NAME, align="C", ln=True)
        self.ln(15)


def generate_pdf(total_sales, top_products, chart_path, pdf_path):
    pdf = CorporatePDF()
    pdf.add_page()

    pdf.set_text_color(0, 0, 0)
    pdf.set_font("Arial", "", 12)
    pdf.cell(0, 10, f"Total Monthly Sales: ${total_sales:,.2f}", ln=True)
    pdf.ln(10)

    pdf.image(chart_path, x=25, w=160)
    pdf.ln(10)

    pdf.set_font("Arial", "B", 12)
    pdf.cell(100, 10, "Product", border=1)
    pdf.cell(40, 10, "Sales", border=1, ln=True)

    pdf.set_font("Arial", "", 12)
    for _, row in top_products.iterrows():
        pdf.cell(100, 10, row["product"], border=1)
        pdf.cell(40, 10, f"${row['sales_amount']:,.2f}", border=1, ln=True)

    pdf.set_y(-15)
    pdf.set_font("Arial", "I", 8)
    pdf.cell(0, 10, f"Generated on {datetime.now().strftime('%Y-%m-%d')}", align="C")

    pdf.output(pdf_path)


# ---------------------------
# MAIN
# ---------------------------
if __name__ == "__main__":
    args = get_arguments()

    output_folder = create_output_folder(args.year, args.month)

    sales_df = load_and_clean_data(DATA_PATH)
    total_sales, top_products_summary = analyze_sales(sales_df)

    chart_output_path = os.path.join(output_folder, "sales_by_product_chart.png")
    generate_sales_chart(top_products_summary, chart_output_path)

    pdf_output_path = os.path.join(output_folder, "monthly_sales_report.pdf")
    generate_pdf(total_sales, top_products_summary, chart_output_path, pdf_output_path)

    print("Report generated successfully.")

"""
Invoice CSV to API Automation Tool
-----------------------------------
Reads invoices from a CSV file, validates each row, converts valid rows
to JSON, POSTs them to a REST API, and generates a status report CSV.

Flow:
    CSV File -> Pandas -> Validate -> JSON -> REST API (POST) -> Report

Copyright (c) 2026 Nikhil Kumar Dogra
All rights reserved.
"""

import os
import sys
import json
import pandas as pd
import requests

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Input file: supports .csv, .xlsx, and .xls — just point this at whichever
# file you have. Change the filename here if your file is named differently.
INPUT_FILE = os.path.join(BASE_DIR, "data", "invoices.xlsx")

# If you're using an Excel file with multiple sheets, set the sheet name here.
# Leave as 0 to read the first sheet.
EXCEL_SHEET_NAME = 0

REPORT_CSV = os.path.join(BASE_DIR, "reports", "report.csv")

API_URL = "https://dummyjson.com/posts/add"
REQUEST_TIMEOUT = 10  # seconds

# DummyJSON (and many APIs) block requests that don't look like they're
# coming from a real client. Python's default User-Agent ("python-requests/x.x")
# often gets a 403. Sending browser-like headers fixes this.
HEADERS = {
    "Content-Type": "application/json",
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept": "application/json",
}


# ---------------------------------------------------------------------------
# Step 1: Read CSV or Excel
# ---------------------------------------------------------------------------
def read_invoices(file_path: str) -> pd.DataFrame:
    """
    Read invoices from CSV or Excel (.xlsx/.xls) into a DataFrame.
    File type is auto-detected from the extension.
    Exits gracefully if the file is missing or unreadable.
    """
    if not os.path.exists(file_path):
        print(f"✖ ERROR: Input file not found at '{file_path}'")
        sys.exit(1)

    ext = os.path.splitext(file_path)[1].lower()

    try:
        if ext == ".csv":
            df = pd.read_csv(file_path, dtype={"InvoiceNo": str, "Customer": str})
        elif ext in (".xlsx", ".xls"):
            df = pd.read_excel(
                file_path,
                sheet_name=EXCEL_SHEET_NAME,
                dtype={"InvoiceNo": str, "Customer": str},
                engine="openpyxl" if ext == ".xlsx" else None,
            )
        else:
            print(f"✖ ERROR: Unsupported file type '{ext}'. Use .csv, .xlsx, or .xls")
            sys.exit(1)
    except Exception as e:
        print(f"✖ ERROR: Failed to read '{file_path}' -> {e}")
        sys.exit(1)

    # Normalize column names (strips stray spaces from Excel headers)
    df.columns = [str(c).strip() for c in df.columns]

    required_cols = {"InvoiceNo", "Customer", "Amount"}
    missing_cols = required_cols - set(df.columns)
    if missing_cols:
        print(f"✖ ERROR: Missing required column(s): {', '.join(missing_cols)}")
        sys.exit(1)

    return df


# ---------------------------------------------------------------------------
# Step 2: Validate a single row
# ---------------------------------------------------------------------------
def validate_row(row: pd.Series):
    """
    Validate a single invoice row.
    Returns (is_valid: bool, reason: str)
    """
    customer = row.get("Customer")
    amount = row.get("Amount")

    # Check Customer is not empty / NaN
    if pd.isna(customer) or str(customer).strip() == "":
        return False, "Customer Missing"

    # Check Amount is a valid positive number
    try:
        amount_val = float(amount)
    except (ValueError, TypeError):
        return False, "Invalid Amount"

    if amount_val <= 0:
        return False, "Invalid Amount"

    return True, "-"


# ---------------------------------------------------------------------------
# Step 3: Convert valid row to JSON payload
# ---------------------------------------------------------------------------
def row_to_json(row: pd.Series) -> dict:
    return {
        # DummyJSON's /posts/add endpoint requires "userId" (and works best
        # with "title"/"body") — these are dummy-API requirements, not real
        # invoice fields. Your actual invoicing API likely won't need them;
        # just remove userId/title/body once you swap in the real endpoint.
        "userId": 1,
        "title": f"Invoice {row['InvoiceNo']}",
        "body": f"Invoice for {row['Customer']} - Amount: {row['Amount']}",
        # Actual invoice data
        "invoice_no": row["InvoiceNo"],
        "customer": row["Customer"],
        "amount": float(row["Amount"]),
    }


# ---------------------------------------------------------------------------
# Step 4: POST to REST API
# ---------------------------------------------------------------------------
def post_invoice(payload: dict):
    """
    Send invoice data to the API.
    Returns (success: bool, reason: str)
    """
    try:
        response = requests.post(
            API_URL, json=payload, headers=HEADERS, timeout=REQUEST_TIMEOUT
        )
        if response.status_code in (200, 201):
            return True, "-"
        else:
            # Print response body to help debug why the API rejected the request
            print(f"   ↳ Debug: {response.status_code} response body: {response.text[:200]}")
            return False, f"API Error {response.status_code}"
    except requests.exceptions.Timeout:
        return False, "Request Timeout"
    except requests.exceptions.ConnectionError:
        return False, "Connection Error"
    except requests.exceptions.RequestException as e:
        return False, f"Request Failed: {e}"


# ---------------------------------------------------------------------------
# Step 5 & 6: Process all invoices + build report
# ---------------------------------------------------------------------------
def process_invoices(df: pd.DataFrame):
    results = []

    print("\n Processing Invoices...\n" + "-" * 40)

    for _, row in df.iterrows():
        invoice_no = row.get("InvoiceNo", "UNKNOWN")

        # Step 2: Validate
        is_valid, reason = validate_row(row)

        if not is_valid:
            print(f"✖ {invoice_no} Failed - {reason}")
            results.append(
                {"InvoiceNo": invoice_no, "Status": "Failed", "Reason": reason}
            )
            continue

        # Step 3: Convert to JSON
        payload = row_to_json(row)

        # Step 4: POST to API
        success, api_reason = post_invoice(payload)

        if success:
            print(f"✔ {invoice_no} Success")
            results.append(
                {"InvoiceNo": invoice_no, "Status": "Success", "Reason": "-"}
            )
        else:
            print(f"✖ {invoice_no} Failed - {api_reason}")
            results.append(
                {"InvoiceNo": invoice_no, "Status": "Failed", "Reason": api_reason}
            )

    print("-" * 40)
    return results


# ---------------------------------------------------------------------------
# Step 6: Generate report.csv
# ---------------------------------------------------------------------------
def generate_report(results: list, report_path: str):
    os.makedirs(os.path.dirname(report_path), exist_ok=True)
    report_df = pd.DataFrame(results, columns=["InvoiceNo", "Status", "Reason"])
    report_df.to_csv(report_path, index=False)
    print(f"\n📄 Report generated at: {report_path}")

    total = len(results)
    success_count = sum(1 for r in results if r["Status"] == "Success")
    failed_count = total - success_count
    print(f"\nSummary: {total} total | {success_count} success | {failed_count} failed")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main():
    df = read_invoices(INPUT_FILE)
    results = process_invoices(df)
    generate_report(results, REPORT_CSV)


if __name__ == "__main__":
    main()
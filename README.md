# Invoice CSV to API Automation Tool

Accountants manually enter invoices from Excel/CSV into software every day.
This tool automates that process — it reads the CSV, validates the data,
converts it to JSON, POSTs it to a REST API, and generates a report.

## Flow

```
CSV File
   │
   ▼
Read using Pandas
   │
   ▼
Validate Data
   │
   ▼
Convert to JSON
   │
   ▼
REST API (POST)
   │
   ▼
Generate Report
```

## Folder Structure

```
invoice-automation-tool/
│
├── data/
│   └── invoices.csv       # Input invoices
│
├── reports/
│   └── report.csv         # Auto-generated after run
│
├── main.py                # Main automation script
├── requirements.txt
└── README.md
```

## Setup

1. Create a virtual environment (recommended):
   ```bash
   python -m venv venv
   source venv/bin/activate   # Windows: venv\Scripts\activate
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

```bash
python main.py
```

The script reads `data/invoices.csv` (or `.xlsx`), validates each row, POSTs
valid invoices to `https://dummyjson.com/posts/add`, and generates
`reports/report.csv`.

## Validation Rules

| Rule                   | Reason if Failed     |
|------------------------|-----------------------|
| Customer name empty    | `Customer Missing`   |
| Amount <= 0 or invalid | `Invalid Amount`     |

## Sample Console Output

```
 Processing Invoices...
----------------------------------------
✔ INV001 Success
✔ INV002 Success
✔ INV003 Success
✖ INV004 Failed - Customer Missing
✖ INV005 Failed - Invalid Amount
----------------------------------------

📄 Report generated at: reports/report.csv

Summary: 5 total | 3 success | 2 failed
```

## Sample report.csv

```csv
InvoiceNo,Status,Reason
INV001,Success,-
INV002,Success,-
INV003,Success,-
INV004,Failed,Customer Missing
INV005,Failed,Invalid Amount
```

## Notes

- The API endpoint `https://dummyjson.com/posts/add` is a dummy/test API —
  replace it with your actual accounting software's API endpoint
  (`API_URL` variable in `main.py`) for real use.
- If the real API requires authentication, add
  `headers={"Authorization": "Bearer <token>"}` inside the `post_invoice()`
  function.
- Column names (`InvoiceNo`, `Customer`, `Amount`) are case-sensitive —
  adjust them in `main.py` to match your real file if needed.
- Both CSV and Excel (`.xlsx`/`.xls`) input files are supported — set
  `INPUT_FILE` in `main.py` to point at whichever file you're using.

## Skills Covered

- Python
- Pandas
- Requests
- REST API Integration
- JSON
- CSV/Excel Processing
- Data Automation
- Error Handling

---

## Author

*Nikhil Kumar Dogra*

Copyright (c) 2026 Nikhil Kumar Dogra. All rights reserved.
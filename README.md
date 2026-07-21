# Invoice CSV to API Automation Tool

Accountant har roz Excel/CSV se invoices manually software me enter karta hai.
Ye tool us process ko automate karta hai — CSV padhta hai, data validate karta hai,
JSON me convert karke REST API par POST karta hai, aur ek report generate karta hai.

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

Script `data/invoices.csv` padhega, har row validate karega, valid invoices ko
`https://dummyjson.com/posts/add` par POST karega, aur `reports/report.csv`
generate karega.

## Validation Rules

| Rule                | Reason if Failed     |
|----------------------|----------------------|
| Customer name empty  | `Customer Missing`   |
| Amount <= 0 or invalid | `Invalid Amount`   |git add .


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

- API endpoint `https://dummyjson.com/posts/add` ek dummy/test API hai — real
  invoices ko apne actual accounting software/API endpoint se replace karein
  (`API_URL` variable in `main.py`).
- Agar API authentication chahiye (API key/token), to `post_invoice()` function
  me `headers={"Authorization": "Bearer <token>"}` add kar sakte hain.
- CSV column names (`InvoiceNo`, `Customer`, `Amount`) case-sensitive hain —
  apne real CSV ke hisaab se `main.py` me adjust karein.

## Skills Covered

- Python
- Pandas
- Requests
- REST API Integration
- JSON
- CSV Processing
- Data Automation
- Error Handling

---

## Author

**Nikhil Kumar Dogra**

Copyright (c) 2026 Nikhil Kumar Dogra. All rights reserved.
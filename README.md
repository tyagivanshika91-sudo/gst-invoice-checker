# GST Invoice Checker

A portfolio project demonstrating invoice-to-purchase-ledger reconciliation, mismatch detection, vendor risk analytics, PostgreSQL, SQL and Streamlit.

## Important scope note
This project uses synthetic demonstration data. GSTIN validation checks format only; it does not verify GST registration or legal status. Vendor risk scores are experimental indicators, not official ratings. Tax calculations are simplified for educational demonstration.

## Features
- Synthetic supplier, invoice and purchase-ledger data generation
- Detection of missing ledger records, duplicate invoices, amount, tax, GSTIN and date mismatches
- Experimental vendor risk scoring
- PostgreSQL storage and SQL analytics
- Streamlit dashboard with Overview, Mismatch Explorer, Vendor Risk, SQL Insights and exports
- CSV and Excel report downloads

## Setup (Windows PowerShell)
1. Install Python and PostgreSQL.
2. Extract this project folder.
3. Open the folder in VS Code.
4. Create and activate a virtual environment:

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

5. Install packages:

   ```powershell
   pip install -r requirements.txt
   ```

6. Copy `.env.example` to `.env` and replace `YOUR_PASSWORD` with your local PostgreSQL password. Never upload `.env` to GitHub.
7. Create a PostgreSQL database named `gst_invoice_checker`.
8. Generate demo data and reports:

   ```powershell
   python src/generate_data.py
   python src/reconciliation.py
   python src/vendor_risk.py
   ```

9. Import CSV data into PostgreSQL:

   ```powershell
   python import_data.py
   ```

10. Launch the dashboard:

   ```powershell
   streamlit run app.py
   ```

## Existing database
If you already have generated CSV files and imported tables, back up your `data` folder and `.env` before replacing anything. You can use your existing data with the dashboard and re-import only when needed.

## Project structure
- `app.py` — Streamlit application
- `src/` — data generation, reconciliation, risk scoring and GSTIN format validation
- `data/` — generated CSV files (created by the generator)
- `sql/` — reusable SQL analysis queries
- `db_connection.py` — PostgreSQL connection
- `import_data.py` — CSV-to-PostgreSQL loader


## Streamlit Community Cloud deployment

This repository supports a database-free public demo. When `DATABASE_URL` is not configured, the app automatically generates the synthetic CSV files and runs in **Demo mode**. PostgreSQL is optional for the hosted demo.

1. Push the project to a public GitHub repository.
2. In Streamlit Community Cloud, create a new app from that repository.
3. Set the main file path to `app.py`.
4. Leave the app Secrets section empty for the database-free demo.
5. Deploy. The first startup generates 300 vendors, 5,000 invoices, a test purchase ledger, reconciliation results and vendor risk results.

To use PostgreSQL instead, configure `DATABASE_URL` in Streamlit secrets with a valid connection string and ensure the three required tables (`invoices`, `reconciliation_results`, `vendor_risk_report`) exist.

The hosted demo uses synthetic data only. Its generated CSV files are runtime data and are not committed to the repository.

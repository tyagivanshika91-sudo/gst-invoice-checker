from pathlib import Path
import pandas as pd
from db_connection import engine

DATA_DIR = Path(__file__).resolve().parent / "data"
TABLES = {
    "vendors.csv": "vendors",
    "invoices.csv": "invoices",
    "purchase_ledger.csv": "purchase_ledger",
    "purchase_ledger_test.csv": "purchase_ledger_test",
    "reconciliation_results.csv": "reconciliation_results",
    "vendor_risk_report.csv": "vendor_risk_report",
}

def main():
    for filename, table in TABLES.items():
        path = DATA_DIR / filename
        if not path.exists():
            print(f"SKIP: {filename} not found")
            continue
        df = pd.read_csv(path)
        df.to_sql(table, engine, if_exists="replace", index=False, chunksize=1000)
        print(f"Imported {filename}: {len(df):,} rows -> {table}")
    print("Import finished.")

if __name__ == "__main__":
    main()

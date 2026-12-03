from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"

def main():
    inv = pd.read_csv(DATA / "invoices.csv")
    led = pd.read_csv(DATA / "purchase_ledger_test.csv")
    counts = led.groupby("recorded_invoice_number").size().rename("ledger_entry_count")
    merged = inv.merge(
        led,
        left_on="invoice_number",
        right_on="recorded_invoice_number",
        how="left",
        suffixes=("_x", "_y")
    )
    merged["ledger_entry_count"] = merged["invoice_number"].map(counts).fillna(0).astype(int)
    merged["missing_ledger"] = merged["ledger_id"].isna()
    merged["duplicate_invoice"] = merged["ledger_entry_count"] > 1
    merged["amount_mismatch"] = (
        merged["recorded_total_amount"].notna() &
        ((merged["total_amount"] - merged["recorded_total_amount"]).abs() > 1)
    )
    merged["tax_mismatch"] = (
        merged["recorded_tax_amount"].notna() &
        ((merged["tax_amount"] - merged["recorded_tax_amount"]).abs() > 1)
    )
    merged["gstin_mismatch"] = (
        merged["recorded_gstin"].notna() &
        (merged["gstin"].astype(str) != merged["recorded_gstin"].astype(str))
    )
    merged["date_mismatch"] = (
        merged["recorded_invoice_date"].notna() &
        (pd.to_datetime(merged["invoice_date"]).dt.date !=
         pd.to_datetime(merged["recorded_invoice_date"]).dt.date)
    )
    flags = {
        "Missing Ledger": "missing_ledger",
        "Duplicate Invoice": "duplicate_invoice",
        "Amount Mismatch": "amount_mismatch",
        "Tax Mismatch": "tax_mismatch",
        "GSTIN Mismatch": "gstin_mismatch",
        "Date Mismatch": "date_mismatch",
    }
    def status(row):
        found = [name for name, col in flags.items() if bool(row[col])]
        return "Matched" if not found else ", ".join(found)
    merged["mismatch_type"] = merged.apply(status, axis=1)
    merged["reconciliation_status"] = merged["mismatch_type"]
    merged.to_csv(DATA / "reconciliation_results.csv", index=False)
    print("Reconciliation complete:", len(merged), "invoices")

if __name__ == "__main__":
    main()

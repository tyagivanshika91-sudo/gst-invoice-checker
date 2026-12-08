from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"

WEIGHTS = {
    "missing_ledger": 3,
    "duplicate_invoice": 5,
    "amount_mismatch": 3,
    "tax_mismatch": 3,
    "gstin_mismatch": 5,
    "date_mismatch": 1,
}

def main():
    df = pd.read_csv(DATA / "reconciliation_results.csv")
    rows = []
    for vendor, group in df.groupby(["vendor_id_x", "vendor_name_x"], dropna=False):
        total = len(group)
        exception_mask = group[list(WEIGHTS)].fillna(False).astype(bool).any(axis=1)
        exceptions = int(exception_mask.sum())
        points = sum(
            int(group[col].fillna(False).astype(bool).sum()) * weight
            for col, weight in WEIGHTS.items()
        )
        score = round(min(100, (points / max(total, 1)) * 10), 2)
        category = "High" if score >= 15 else "Medium" if score >= 5 else "Low"
        rows.append({
            "vendor_id": vendor[0],
            "vendor_name": vendor[1],
            "total_invoices": total,
            "total_exceptions": exceptions,
            "risk_score": score,
            "risk_category": category,
        })
    pd.DataFrame(rows).to_csv(DATA / "vendor_risk_report.csv", index=False)
    print("Vendor risk report generated.")

if __name__ == "__main__":
    main()

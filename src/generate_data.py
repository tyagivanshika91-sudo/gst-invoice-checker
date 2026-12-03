from pathlib import Path
import random
import numpy as np
import pandas as pd
from faker import Faker

fake = Faker("en_IN")
random.seed(42)
np.random.seed(42)
ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
DATA.mkdir(exist_ok=True)

def gstin():
    # Synthetic GSTIN-shaped value; not verified or issued by GST authorities.
    state = f"{random.randint(1, 37):02d}"
    pan = "".join(random.choices("ABCDEFGHIJKLMNOPQRSTUVWXYZ", k=5))
    pan += "".join(random.choices("0123456789", k=4))
    pan += random.choice("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
    return state + pan + "1Z" + random.choice("0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ")

def main():
    vendors = []
    for i in range(1, 301):
        vendors.append({
            "vendor_id": f"V{i:04d}",
            "vendor_name": fake.company(),
            "gstin": gstin(),
            "state": fake.state(),
        })
    v = pd.DataFrame(vendors)
    v.to_csv(DATA / "vendors.csv", index=False)

    invoices = []
    for i in range(1, 5001):
        vendor = v.iloc[random.randrange(len(v))]
        taxable = round(random.uniform(500, 50000), 2)
        rate = random.choice([5, 12, 18, 28])
        tax = round(taxable * rate / 100, 2)
        interstate = random.random() < 0.25
        cgst = 0 if interstate else round(tax / 2, 2)
        sgst = 0 if interstate else round(tax / 2, 2)
        igst = tax if interstate else 0
        invoices.append({
            "invoice_id": f"INV{i:06d}",
            "vendor_id": vendor.vendor_id,
            "vendor_name": vendor.vendor_name,
            "invoice_number": f"{vendor.vendor_id}-{i:05d}",
            "invoice_date": fake.date_between(start_date="-18M", end_date="today").isoformat(),
            "taxable_value": taxable,
            "tax_rate": rate,
            "cgst": cgst, "sgst": sgst, "igst": igst,
            "tax_amount": tax,
            "total_amount": round(taxable + tax, 2),
            "gstin": vendor.gstin,
        })
    inv = pd.DataFrame(invoices)
    inv.to_csv(DATA / "invoices.csv", index=False)

    ledger = inv.iloc[:4500].copy().reset_index(drop=True)
    ledger.insert(0, "ledger_id", [f"LED{i:06d}" for i in range(1, len(ledger)+1)])
    ledger = ledger.rename(columns={
        "invoice_number": "recorded_invoice_number",
        "invoice_date": "recorded_invoice_date",
        "taxable_value": "recorded_taxable_value",
        "tax_amount": "recorded_tax_amount",
        "total_amount": "recorded_total_amount",
        "gstin": "recorded_gstin",
        "vendor_id": "vendor_id",
    })
    ledger.to_csv(DATA / "purchase_ledger.csv", index=False)

    test = ledger.copy()
    test["injected_error"] = "None"
    # Inject 100 examples per error class into distinct rows where possible.
    error_types = ["amount", "tax", "gstin", "date", "duplicate"]
    starts = [0, 100, 200, 300, 400]
    for err, start in zip(error_types, starts):
        for idx in range(start, start + 100):
            if err == "amount":
                test.loc[idx, "recorded_total_amount"] += 250
            elif err == "tax":
                test.loc[idx, "recorded_tax_amount"] += 50
            elif err == "gstin":
                test.loc[idx, "recorded_gstin"] = gstin()
            elif err == "date":
                test.loc[idx, "recorded_invoice_date"] = "2020-01-01"
            elif err == "duplicate":
                duplicate = test.loc[idx].copy()
                duplicate["ledger_id"] = f"DUP{idx:06d}"
                test = pd.concat([test, duplicate.to_frame().T], ignore_index=True)
            test.loc[idx, "injected_error"] = err
    test.to_csv(DATA / "purchase_ledger_test.csv", index=False)
    print("Generated 300 vendors, 5,000 invoices, 4,500 ledger rows and test ledger.")

if __name__ == "__main__":
    main()

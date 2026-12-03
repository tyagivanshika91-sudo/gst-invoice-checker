
import os
import pandas as pd
from sqlalchemy import text
from sklearn.ensemble import IsolationForest

from db_connection import engine

print("Loading invoice data...")

# Fetch invoices from PostgreSQL
df = pd.read_sql("SELECT * FROM invoices", engine)

if df.empty:
    raise ValueError("No invoice data found!")

# Features for anomaly detection
features = [
    "taxable_value",
    "tax_rate",
    "cgst",
    "sgst",
    "igst",
    "tax_amount",
    "total_amount"
]

X = df[features].copy()

# Handle missing and infinite values
X = X.replace([float("inf"), float("-inf")], pd.NA)
X = X.fillna(X.median()).fillna(0)

print("Training Isolation Forest model...")

# Train machine learning model
model = IsolationForest(
    n_estimators=150,
    contamination=0.03,
    random_state=42
)

model.fit(X)

# Predict anomalies
predictions = model.predict(X)
scores = model.decision_function(X)

df["anomaly_status"] = [
    "Anomaly" if p == -1 else "Normal"
    for p in predictions
]

df["anomaly_score"] = scores

# Add simple explanation flags
df["anomaly_reason"] = ""

for index, row in df.iterrows():
    reasons = []

    if row["total_amount"] > df["total_amount"].quantile(0.99):
        reasons.append("Unusually High Invoice Amount")

    if row["tax_amount"] > row["taxable_value"]:
        reasons.append("Unusual Tax Amount")

    if row["cgst"] > 0 and row["igst"] > 0:
        reasons.append("CGST/IGST Combination Check")

    if row["anomaly_status"] == "Anomaly" and not reasons:
        reasons.append("Unusual Transaction Pattern")

    df.at[index, "anomaly_reason"] = ", ".join(reasons)

# Save results
os.makedirs("data", exist_ok=True)

output_file = "data/anomaly_detection_results.csv"
df.to_csv(output_file, index=False)

print("\nANOMALY DETECTION COMPLETED!")
print("Total Invoices:", len(df))
print("Normal Invoices:", (df["anomaly_status"] == "Normal").sum())
print("Anomalies Detected:", (df["anomaly_status"] == "Anomaly").sum())
print("Results saved to:", output_file)
# Save results to PostgreSQL
df.to_sql(
    "anomaly_detection_results",
    engine,
    if_exists="replace",
    index=False
)

print("AI results successfully saved to PostgreSQL!")
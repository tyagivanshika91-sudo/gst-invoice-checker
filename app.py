import io
import pandas as pd
import streamlit as st
import plotly.express as px
import os
from pathlib import Path
from sqlalchemy import create_engine, text

st.set_page_config(page_title="GST Invoice Checker", page_icon="📊", layout="wide")

st.markdown("""
<style>
.block-container {padding-top: 1.5rem; padding-bottom: 2rem;}
[data-testid="stMetric"] {background: #f6f8fb; padding: 14px; border-radius: 12px;}
</style>
""", unsafe_allow_html=True)

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
DATABASE_URL = os.getenv("DATABASE_URL", "").strip()
DEMO_MODE = not bool(DATABASE_URL)

@st.cache_data(ttl=60)
def load_demo_data():
    required = [
        DATA / "invoices.csv",
        DATA / "reconciliation_results.csv",
        DATA / "vendor_risk_report.csv",
    ]
    if not all(path.exists() for path in required):
        from src.generate_data import main as generate_data
        from src.reconciliation import main as run_reconciliation
        from src.vendor_risk import main as build_vendor_risk
        generate_data()
        run_reconciliation()
        build_vendor_risk()
    return (
        pd.read_csv(required[0]),
        pd.read_csv(required[1]),
        pd.read_csv(required[2]),
    )

@st.cache_data(ttl=60)
def load_database_data(database_url):
    db_engine = create_engine(database_url, pool_pre_ping=True)
    with db_engine.connect() as conn:
        invoices = pd.read_sql_query(text('SELECT * FROM "invoices"'), conn)
        results = pd.read_sql_query(text('SELECT * FROM "reconciliation_results"'), conn)
        vendors = pd.read_sql_query(text('SELECT * FROM "vendor_risk_report"'), conn)
    return invoices, results, vendors

try:
    if DEMO_MODE:
        invoices, results, vendors = load_demo_data()
    else:
        invoices, results, vendors = load_database_data(DATABASE_URL)
except Exception as exc:
    st.error(f"Could not load project data: {exc}")
    st.info("For the public demo, leave DATABASE_URL unset. The app will generate synthetic data automatically.")
    st.stop()

st.sidebar.title("GST Invoice Checker")
st.sidebar.caption("Invoice Reconciliation & Vendor Risk Analytics")
page = st.sidebar.radio("Navigation", ["Overview", "Mismatch Explorer", "Vendor Risk", "Export Reports", "SQL Insights"])
if DEMO_MODE:
    st.sidebar.info("Demo mode · Local synthetic data")
else:
    st.sidebar.success("PostgreSQL connected")
st.sidebar.caption("Synthetic demonstration data")
if st.sidebar.button("Refresh data"):
    st.cache_data.clear()
    st.rerun()

st.title("GST Invoice Checker")
st.caption("Invoice reconciliation, mismatch detection and vendor risk analytics")

flags = {
    "Missing Ledger": "missing_ledger",
    "Duplicate Invoice": "duplicate_invoice",
    "Amount Mismatch": "amount_mismatch",
    "Tax Mismatch": "tax_mismatch",
    "GSTIN Mismatch": "gstin_mismatch",
    "Date Mismatch": "date_mismatch",
}

if page == "Overview":
    total = len(results)
    matched = int((results.reconciliation_status == "Matched").sum())
    exceptions = total - matched
    rate = matched / total * 100 if total else 0
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Invoices", f"{total:,}")
    c2.metric("Matched Invoices", f"{matched:,}")
    c3.metric("Exceptions", f"{exceptions:,}")
    c4.metric("Match Rate", f"{rate:.2f}%")
    left, right = st.columns(2)
    with left:
        st.subheader("Reconciliation Status")
        status = results.reconciliation_status.value_counts().rename_axis("Status").reset_index(name="Invoices")
        st.plotly_chart(px.bar(status, x="Status", y="Invoices", color="Status"), use_container_width=True)
    with right:
        st.subheader("Mismatch Categories")
        counts = pd.DataFrame([
            {"Mismatch": label, "Records": int(results[col].fillna(False).astype(bool).sum())}
            for label, col in flags.items()
        ])
        st.plotly_chart(px.bar(counts, x="Mismatch", y="Records", color="Mismatch"), use_container_width=True)
    st.subheader("Recent Reconciliation Records")
    st.dataframe(results.head(25), use_container_width=True, hide_index=True)

elif page == "Mismatch Explorer":
    st.subheader("Mismatch Explorer")
    selected = st.selectbox("Choose mismatch category", list(flags))
    col = flags[selected]
    filtered = results[results[col].fillna(False).astype(bool)].copy()
    query = st.text_input("Search vendor or invoice number")
    if query:
        mask = filtered.astype(str).apply(lambda s: s.str.contains(query, case=False, na=False)).any(axis=1)
        filtered = filtered[mask]
    st.metric("Records Found", len(filtered))
    st.dataframe(filtered, use_container_width=True, hide_index=True)
    st.download_button("Download filtered results", filtered.to_csv(index=False).encode("utf-8"),
                       file_name=f"{selected.lower().replace(' ', '_')}.csv", mime="text/csv")

elif page == "Vendor Risk":
    st.subheader("Vendor Risk Intelligence")
    counts = vendors.risk_category.value_counts()
    a, b, c = st.columns(3)
    a.metric("High Risk", int(counts.get("High", 0)))
    b.metric("Medium Risk", int(counts.get("Medium", 0)))
    c.metric("Low Risk", int(counts.get("Low", 0)))
    st.plotly_chart(px.histogram(vendors, x="risk_score", color="risk_category",
                                 nbins=20, title="Vendor Risk Score Distribution"), use_container_width=True)
    minimum = st.slider("Minimum risk score", 0, 100, 0)
    view = vendors[vendors.risk_score >= minimum].sort_values("risk_score", ascending=False)
    st.dataframe(view, use_container_width=True, hide_index=True)

elif page == "Export Reports":
    st.subheader("Export Reports")
    st.download_button("Download reconciliation CSV", results.to_csv(index=False).encode("utf-8"),
                       "reconciliation_results.csv", "text/csv")
    st.download_button("Download vendor risk CSV", vendors.to_csv(index=False).encode("utf-8"),
                       "vendor_risk_report.csv", "text/csv")
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        results.to_excel(writer, sheet_name="Reconciliation", index=False)
        vendors.to_excel(writer, sheet_name="Vendor Risk", index=False)
        invoices.to_excel(writer, sheet_name="Invoices", index=False)
    st.download_button("Download complete Excel workbook", buffer.getvalue(),
                       "GST_Invoice_Analysis.xlsx",
                       "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")

elif page == "SQL Insights":
    st.subheader("Business SQL Insights")
    if DEMO_MODE:
        risk_summary = (
            vendors.groupby("risk_category", as_index=False)
            .agg(vendors=("vendor_id", "count"), avg_risk_score=("risk_score", "mean"))
            .sort_values("avg_risk_score", ascending=False)
        )
        risk_summary["avg_risk_score"] = risk_summary["avg_risk_score"].round(2)
        top_vendors = vendors[
            ["vendor_name", "total_invoices", "total_exceptions", "risk_score", "risk_category"]
        ].sort_values("risk_score", ascending=False).head(10)
        mismatch_summary = pd.DataFrame([{
            col: int(results[col].fillna(False).astype(bool).sum())
            for col in flags.values()
        }])
        st.caption("These summaries are calculated from the demo dataset. The SQL query file is included in the repository for PostgreSQL use.")
    else:
        db_engine = create_engine(DATABASE_URL, pool_pre_ping=True)
        with db_engine.connect() as conn:
            risk_summary = pd.read_sql_query(text("""
                SELECT risk_category, COUNT(*) AS vendors,
                       ROUND(AVG(risk_score)::numeric, 2) AS avg_risk_score
                FROM vendor_risk_report
                GROUP BY risk_category
                ORDER BY avg_risk_score DESC
            """), conn)
            top_vendors = pd.read_sql_query(text("""
                SELECT vendor_name, total_invoices, total_exceptions, risk_score, risk_category
                FROM vendor_risk_report
                ORDER BY risk_score DESC
                LIMIT 10
            """), conn)
            mismatch_summary = pd.read_sql_query(text("""
                SELECT
                  SUM(CASE WHEN missing_ledger THEN 1 ELSE 0 END) AS missing_ledger,
                  SUM(CASE WHEN duplicate_invoice THEN 1 ELSE 0 END) AS duplicate_invoice,
                  SUM(CASE WHEN amount_mismatch THEN 1 ELSE 0 END) AS amount_mismatch,
                  SUM(CASE WHEN tax_mismatch THEN 1 ELSE 0 END) AS tax_mismatch,
                  SUM(CASE WHEN gstin_mismatch THEN 1 ELSE 0 END) AS gstin_mismatch,
                  SUM(CASE WHEN date_mismatch THEN 1 ELSE 0 END) AS date_mismatch
                FROM reconciliation_results
            """), conn)
    st.markdown("**Risk category summary**")
    st.dataframe(risk_summary, use_container_width=True, hide_index=True)
    st.markdown("**Top 10 vendors by risk score**")
    st.dataframe(top_vendors, use_container_width=True, hide_index=True)
    st.markdown("**Mismatch flag counts**")
    st.dataframe(mismatch_summary, use_container_width=True, hide_index=True)

st.sidebar.divider()
st.sidebar.caption("Built with Python • PostgreSQL • SQL • Pandas • Streamlit")
st.caption("Educational demonstration using synthetic data. GSTIN format checks are not official verification; risk scores are experimental.")
if DEMO_MODE:
    st.caption("Demo mode uses generated CSV data; PostgreSQL is not required to explore this hosted version.")

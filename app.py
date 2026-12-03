
import io
import pandas as pd
import streamlit as st
import plotly.express as px
from sqlalchemy import text
from db_connection import engine

st.set_page_config(
    page_title="GST Invoice Checker",
    page_icon="📊",
    layout="wide"
)

st.markdown("""
<style>
.block-container {
    padding-top: 1.5rem;
    padding-bottom: 2rem;
}
[data-testid="stMetric"] {
    background: #f6f8fb;
    padding: 14px;
    border-radius: 12px;
}
</style>
""", unsafe_allow_html=True)


@st.cache_data(ttl=60)
def load_table(table):
    allowed = {
        "invoices",
        "reconciliation_results",
        "vendor_risk_report",
        "anomaly_detection_results"
    }

    if table not in allowed:
        raise ValueError("Unknown table")

    with engine.connect() as conn:
        return pd.read_sql_query(
            text(f'SELECT * FROM "{table}"'),
            conn
        )


try:
    invoices = load_table("invoices")
    results = load_table("reconciliation_results")
    vendors = load_table("vendor_risk_report")
    anomalies = load_table("anomaly_detection_results")

except Exception as exc:
    st.error(f"Database load failed: {exc}")
    st.stop()


st.sidebar.title("GST Invoice Checker")
st.sidebar.caption("Invoice Reconciliation & Vendor Risk Analytics")

pages = [
    "Overview",
    "Mismatch Explorer",
    "Vendor Risk",
    "AI Anomaly Detection",
    "Export Reports",
    "SQL Insights"
]

page = st.sidebar.radio("Navigation", pages)

st.sidebar.success("PostgreSQL connected")
st.sidebar.caption("Synthetic demonstration data")

if st.sidebar.button("Refresh database data"):
    st.cache_data.clear()
    st.rerun()


st.title("GST Invoice Checker")
st.caption(
    "Invoice reconciliation, mismatch detection "
    "and vendor risk analytics"
)


flags = {
    "Missing Ledger": "missing_ledger",
    "Duplicate Invoice": "duplicate_invoice",
    "Amount Mismatch": "amount_mismatch",
    "Tax Mismatch": "tax_mismatch",
    "GSTIN Mismatch": "gstin_mismatch",
    "Date Mismatch": "date_mismatch"
}


# --------------------------------------------------
# OVERVIEW
# --------------------------------------------------

if page == "Overview":

    total = len(results)

    matched = int(
        (results.reconciliation_status == "Matched").sum()
    )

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

        status = (
            results.reconciliation_status
            .value_counts()
            .rename_axis("Status")
            .reset_index(name="Invoices")
        )

        st.plotly_chart(
            px.bar(
                status,
                x="Status",
                y="Invoices",
                color="Status"
            ),
            use_container_width=True
        )

    with right:
        st.subheader("Mismatch Categories")

        counts = pd.DataFrame([
            {
                "Mismatch": label,
                "Records": int(
                    results[col].fillna(False).astype(bool).sum()
                )
            }
            for label, col in flags.items()
        ])

        st.plotly_chart(
            px.bar(
                counts,
                x="Mismatch",
                y="Records",
                color="Mismatch"
            ),
            use_container_width=True
        )

    st.subheader("Recent Reconciliation Records")

    st.dataframe(
        results.head(25),
        use_container_width=True,
        hide_index=True
    )


# --------------------------------------------------
# MISMATCH EXPLORER
# --------------------------------------------------

elif page == "Mismatch Explorer":

    st.subheader("Mismatch Explorer")

    selected = st.selectbox(
        "Choose mismatch category",
        list(flags)
    )

    col = flags[selected]

    filtered = results[
        results[col].fillna(False).astype(bool)
    ].copy()

    query = st.text_input(
        "Search vendor or invoice number"
    )

    if query:
        mask = filtered.astype(str).apply(
            lambda s: s.str.contains(
                query,
                case=False,
                na=False
            )
        ).any(axis=1)

        filtered = filtered[mask]

    st.metric("Records Found", len(filtered))

    st.dataframe(
        filtered,
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        "Download filtered results",
        filtered.to_csv(index=False).encode("utf-8"),
        file_name=f"{selected.lower().replace(' ', '_')}.csv",
        mime="text/csv"
    )


# --------------------------------------------------
# VENDOR RISK
# --------------------------------------------------

elif page == "Vendor Risk":

    st.subheader("Vendor Risk Intelligence")

    counts = vendors.risk_category.value_counts()

    a, b, c = st.columns(3)

    a.metric("High Risk", int(counts.get("High", 0)))
    b.metric("Medium Risk", int(counts.get("Medium", 0)))
    c.metric("Low Risk", int(counts.get("Low", 0)))

    st.plotly_chart(
        px.histogram(
            vendors,
            x="risk_score",
            color="risk_category",
            nbins=20,
            title="Vendor Risk Score Distribution"
        ),
        use_container_width=True
    )

    minimum = st.slider(
        "Minimum risk score",
        0,
        100,
        0
    )

    view = vendors[
        vendors.risk_score >= minimum
    ].sort_values(
        "risk_score",
        ascending=False
    )

    st.dataframe(
        view,
        use_container_width=True,
        hide_index=True
    )


    # --------------------------------------------------
    # COMBINED VENDOR RISK + AI INTELLIGENCE
    # --------------------------------------------------

    st.divider()
    st.subheader("Combined Vendor Risk Intelligence")
    st.caption(
        "Comparison of existing vendor risk scores with "
        "machine-learning anomaly indicators."
    )

    ai_vendor_summary = (
        anomalies.groupby("vendor_name")
        .agg(
            ai_total_invoices=("vendor_name", "count"),
            ai_anomalies=(
                "anomaly_status",
                lambda values: (values == "Anomaly").sum()
            )
        )
        .reset_index()
    )

    ai_vendor_summary["ai_anomaly_rate"] = (
        ai_vendor_summary["ai_anomalies"]
        / ai_vendor_summary["ai_total_invoices"] * 100
    ).round(2)

    combined_vendor = vendors.merge(
        ai_vendor_summary,
        on="vendor_name",
        how="left"
    )

    combined_vendor[
        ["ai_total_invoices", "ai_anomalies", "ai_anomaly_rate"]
    ] = combined_vendor[
        ["ai_total_invoices", "ai_anomalies", "ai_anomaly_rate"]
    ].fillna(0)

    st.markdown("### Highest Priority Vendors")

    priority_vendors = combined_vendor.sort_values(
        ["risk_score", "ai_anomalies"],
        ascending=[False, False]
    ).head(10)

    st.dataframe(
        priority_vendors[
            [
                "vendor_name",
                "risk_score",
                "risk_category",
                "total_exceptions",
                "ai_anomalies",
                "ai_anomaly_rate"
            ]
        ],
        use_container_width=True,
        hide_index=True
    )

    st.markdown("### Risk Score vs AI Anomaly Rate")

    combined_chart = px.scatter(
        combined_vendor,
        x="risk_score",
        y="ai_anomaly_rate",
        size="ai_anomalies",
        color="risk_category",
        hover_name="vendor_name",
        title="Vendor Risk and AI Anomaly Comparison",
        labels={
            "risk_score": "Existing Vendor Risk Score",
            "ai_anomaly_rate": "AI Anomaly Rate (%)",
            "risk_category": "Risk Category"
        }
    )

    st.plotly_chart(
        combined_chart,
        use_container_width=True
    )

    st.download_button(
        "Download Combined Vendor Intelligence Report",
        combined_vendor.to_csv(index=False).encode("utf-8"),
        file_name="Combined_Vendor_Intelligence.csv",
        mime="text/csv"
    )

    # --------------------------------------------------
    # VENDOR INVESTIGATION
    # --------------------------------------------------

    st.divider()
    st.subheader("Vendor Investigation")

    vendor_options = sorted(
        anomalies["vendor_name"].dropna().unique().tolist()
    )

    if vendor_options:
        selected_vendor = st.selectbox(
            "Select a vendor for detailed investigation",
            vendor_options
        )

        selected_data = anomalies[
            anomalies["vendor_name"] == selected_vendor
        ].copy()

        selected_anomalies = selected_data[
            selected_data["anomaly_status"] == "Anomaly"
        ].copy()

        total_vendor_invoices = len(selected_data)
        vendor_anomaly_count = len(selected_anomalies)
        vendor_anomaly_rate = (
            vendor_anomaly_count / total_vendor_invoices * 100
            if total_vendor_invoices else 0
        )

        v1, v2, v3 = st.columns(3)
        v1.metric("Total Invoices", total_vendor_invoices)
        v2.metric("AI Anomalies", vendor_anomaly_count)
        v3.metric("Anomaly Rate", f"{vendor_anomaly_rate:.2f}%")

        st.markdown("### Suspicious Invoices")

        if not selected_anomalies.empty:
            st.dataframe(
                selected_anomalies,
                use_container_width=True,
                hide_index=True
            )

            if "anomaly_reason" in selected_anomalies.columns:
                reason_summary = (
                    selected_anomalies["anomaly_reason"]
                    .fillna("Unspecified")
                    .replace("", "Unspecified")
                    .value_counts()
                    .rename_axis("Reason")
                    .reset_index(name="Invoices")
                )
                st.markdown("### Anomaly Reasons")
                st.dataframe(
                    reason_summary,
                    use_container_width=True,
                    hide_index=True
                )
        else:
            st.success("No AI anomalies detected for this vendor.")
    else:
        st.info("No vendor records are available for investigation.")


# --------------------------------------------------
# AI ANOMALY DETECTION
# --------------------------------------------------

elif page == "AI Anomaly Detection":

    st.subheader("AI-Powered Invoice Anomaly Detection")

    st.caption(
        "Machine Learning model: Isolation Forest"
    )

    total_ai = len(anomalies)

    anomaly_data = anomalies[
        anomalies["anomaly_status"] == "Anomaly"
    ].copy()

    normal_count = int(
        (anomalies["anomaly_status"] == "Normal").sum()
    )

    anomaly_count = len(anomaly_data)

    anomaly_rate = (
        anomaly_count / total_ai * 100
        if total_ai else 0
    )

    a, b, c, d = st.columns(4)

    a.metric("Total Invoices", f"{total_ai:,}")
    b.metric("Normal Invoices", f"{normal_count:,}")
    c.metric("Anomalies Detected", f"{anomaly_count:,}")
    d.metric("Anomaly Rate", f"{anomaly_rate:.2f}%")

    st.divider()

    left, right = st.columns(2)

    with left:
        st.markdown("**Normal vs Anomaly Distribution**")

        distribution = pd.DataFrame({
            "Status": ["Normal", "Anomaly"],
            "Invoices": [normal_count, anomaly_count]
        })

        st.plotly_chart(
            px.pie(
                distribution,
                names="Status",
                values="Invoices",
                hole=0.5
            ),
            use_container_width=True
        )

    with right:
        st.markdown("**Anomaly Score Distribution**")

        st.plotly_chart(
            px.histogram(
                anomalies,
                x="anomaly_score",
                color="anomaly_status",
                nbins=30
            ),
            use_container_width=True
        )

    st.divider()

    st.markdown("### Suspicious Invoice Records")

    if not anomaly_data.empty:

        if "anomaly_reason" in anomaly_data.columns:
            reasons = anomaly_data[
                "anomaly_reason"
            ].value_counts().reset_index()

            reasons.columns = ["Reason", "Invoices"]

            st.markdown("**Detected anomaly reasons**")

            st.dataframe(
                reasons,
                use_container_width=True,
                hide_index=True
            )

        search = st.text_input(
            "Search suspicious invoice or vendor"
        )

        if search:
            mask = anomaly_data.astype(str).apply(
                lambda s: s.str.contains(
                    search,
                    case=False,
                    na=False
                )
            ).any(axis=1)

            anomaly_data = anomaly_data[mask]

        st.metric(
            "Suspicious Records Displayed",
            len(anomaly_data)
        )

        st.dataframe(
            anomaly_data,
            use_container_width=True,
            hide_index=True
        )

        st.download_button(
            "Download AI Anomaly Report",
            anomaly_data.to_csv(
                index=False
            ).encode("utf-8"),
            file_name="AI_Anomaly_Report.csv",
            mime="text/csv"
        )

    else:
        st.success("No anomalies found in the current dataset.")

    st.info(
        "Note: Isolation Forest identifies unusual transaction "
        "patterns. An anomaly is not proof of fraud or GST violation."
    )


# --------------------------------------------------
# EXPORT REPORTS
# --------------------------------------------------

elif page == "Export Reports":

    st.subheader("Export Reports")

    st.download_button(
        "Download reconciliation CSV",
        results.to_csv(index=False).encode("utf-8"),
        "reconciliation_results.csv",
        "text/csv"
    )

    st.download_button(
        "Download vendor risk CSV",
        vendors.to_csv(index=False).encode("utf-8"),
        "vendor_risk_report.csv",
        "text/csv"
    )

    st.download_button(
        "Download AI anomaly CSV",
        anomalies.to_csv(index=False).encode("utf-8"),
        "AI_Anomaly_Report.csv",
        "text/csv"
    )

    buffer = io.BytesIO()

    with pd.ExcelWriter(
        buffer,
        engine="openpyxl"
    ) as writer:

        results.to_excel(
            writer,
            sheet_name="Reconciliation",
            index=False
        )

        vendors.to_excel(
            writer,
            sheet_name="Vendor Risk",
            index=False
        )

        invoices.to_excel(
            writer,
            sheet_name="Invoices",
            index=False
        )

        anomalies.to_excel(
            writer,
            sheet_name="AI Anomalies",
            index=False
        )

    st.download_button(
        "Download Complete Excel Workbook",
        buffer.getvalue(),
        "GST_Invoice_Analysis.xlsx",
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )


# --------------------------------------------------
# SQL INSIGHTS
# --------------------------------------------------

elif page == "SQL Insights":

    st.subheader("Business SQL Insights")

    with engine.connect() as conn:

        risk_summary = pd.read_sql_query(
            text("""
                SELECT
                    risk_category,
                    COUNT(*) AS vendors,
                    ROUND(
                        AVG(risk_score)::numeric, 2
                    ) AS avg_risk_score
                FROM vendor_risk_report
                GROUP BY risk_category
                ORDER BY avg_risk_score DESC
            """),
            conn
        )

        top_vendors = pd.read_sql_query(
            text("""
                SELECT
                    vendor_name,
                    total_invoices,
                    total_exceptions,
                    risk_score,
                    risk_category
                FROM vendor_risk_report
                ORDER BY risk_score DESC
                LIMIT 10
            """),
            conn
        )

        mismatch_summary = pd.read_sql_query(
            text("""
                SELECT
                    SUM(CASE WHEN missing_ledger THEN 1 ELSE 0 END)
                        AS missing_ledger,
                    SUM(CASE WHEN duplicate_invoice THEN 1 ELSE 0 END)
                        AS duplicate_invoice,
                    SUM(CASE WHEN amount_mismatch THEN 1 ELSE 0 END)
                        AS amount_mismatch,
                    SUM(CASE WHEN tax_mismatch THEN 1 ELSE 0 END)
                        AS tax_mismatch,
                    SUM(CASE WHEN gstin_mismatch THEN 1 ELSE 0 END)
                        AS gstin_mismatch,
                    SUM(CASE WHEN date_mismatch THEN 1 ELSE 0 END)
                        AS date_mismatch
                FROM reconciliation_results
            """),
            conn
        )

    st.markdown("**Risk category summary**")
    st.dataframe(
        risk_summary,
        use_container_width=True,
        hide_index=True
    )

    st.markdown("**Top 10 vendors by risk score**")
    st.dataframe(
        top_vendors,
        use_container_width=True,
        hide_index=True
    )

    st.markdown("**Mismatch flag counts**")
    st.dataframe(
        mismatch_summary,
        use_container_width=True,
        hide_index=True
    )


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.sidebar.divider()

st.sidebar.caption(
    "Built with Python • PostgreSQL • SQL • Pandas • Streamlit • ML"
)

st.caption(
    "Educational demonstration using synthetic data. "
    "GSTIN format checks are not official verification; "
    "vendor risk scores are experimental and ML anomalies "
    "are not proof of fraud."
)

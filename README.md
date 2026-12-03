\# GST Invoice Checker

\### AI-Powered Invoice Reconciliation \& Vendor Risk Analytics



A Python, PostgreSQL and Streamlit-based analytics project that automates invoice-to-purchase-ledger reconciliation, identifies financial mismatches, and provides vendor risk insights using machine learning.



\## Key Features



\- \*\*Invoice Reconciliation:\*\* Identifies missing ledger records, duplicate invoices, amount mismatches, tax mismatches, GSTIN mismatches and date mismatches.

\- \*\*Vendor Risk Analytics:\*\* Calculates experimental vendor risk scores and categorizes vendors into Low, Medium and High risk.

\- \*\*AI Anomaly Detection:\*\* Uses Isolation Forest to identify unusual invoice transaction patterns.

\- \*\*Vendor Intelligence:\*\* Combines traditional vendor risk scores with machine-learning anomaly indicators.

\- \*\*Vendor Investigation:\*\* Provides vendor-level invoice analysis and suspicious transaction details.

\- \*\*Interactive Dashboard:\*\* Streamlit dashboard with Overview, Mismatch Explorer, Vendor Risk, AI Anomaly Detection, SQL Insights and Export Reports.

\- \*\*Report Generation:\*\* Download CSV and Excel reports for analysis.



\## Technology Stack



| Category | Technologies |

|---|---|

| Programming | Python |

| Database | PostgreSQL |

| Data Analysis | Pandas, NumPy |

| Machine Learning | Scikit-learn, Isolation Forest |

| Visualization | Plotly |

| Dashboard | Streamlit |

| Database Connectivity | SQLAlchemy, Psycopg2 |

| Reporting | CSV, Excel |



\## Project Architecture



1\. Synthetic invoice and vendor data generation.

2\. Invoice reconciliation against purchase-ledger records.

3\. Mismatch classification and exception reporting.

4\. Vendor risk scoring and categorization.

5\. Machine-learning anomaly detection.

6\. PostgreSQL storage and SQL-based analytics.

7\. Interactive dashboard and downloadable reports.



\## Dashboard Modules



\- Business Overview

\- Mismatch Explorer

\- Vendor Risk Analysis

\- Combined Vendor Risk Intelligence

\- Vendor Investigation

\- AI Anomaly Detection

\- SQL Insights

\- Export Reports



\## Demonstration Results



\- 5,000 synthetic invoices

\- 300 vendors

\- 4,007 matched invoices

\- 993 reconciliation exceptions

\- 80.14% reconciliation match rate

\- 150 machine-learning flagged anomalies



\*These are demonstration dataset results, not real GST transaction statistics.\*



\## Installation and Setup



\### 1. Requirements

\- Python

\- PostgreSQL

\- Git (optional)



\### 2. Install dependencies



```powershell

python -m venv .venv

.\\.venv\\Scripts\\Activate.ps1

pip install -r requirements.txt

```



\### 3. Configure environment



Copy `.env.example` to `.env` and configure your local PostgreSQL connection.



Never upload `.env` or database passwords to GitHub.



\### 4. Create database



Create a PostgreSQL database named:



```sql

CREATE DATABASE gst\_invoice\_checker;

```



\### 5. Generate data and analysis



Run these commands only if you need to regenerate the demonstration dataset:



```powershell

python src/generate\_data.py

python src/reconciliation.py

python src/vendor\_risk.py

python -m src.anomaly\_detection

```



\### 6. Import data



```powershell

python import\_data.py

```



\### 7. Launch dashboard



```powershell

streamlit run app.py

```



\## Important Limitations



\- Uses synthetic demonstration data.

\- GSTIN checks validate format only, not official GST registration.

\- Vendor risk scores are experimental indicators.

\- Isolation Forest flags unusual patterns; an anomaly is not proof of fraud.

\- Tax calculations are simplified for educational demonstration.



\## Future Enhancements



\- Integration with authorized GST data sources.

\- OCR-based invoice extraction.

\- Automated email alerts for unusual transactions.

\- Advanced vendor risk models.

\- Role-based access and audit logs.

\- Cloud deployment.



\## Author



\*\*Vanshika Tyagi\*\*



BCA | Data Analytics



GitHub: \[tyagivanshika91-sudo](https://github.com/tyagivanshika91-sudo)


-- 1. Reconciliation summary
SELECT reconciliation_status, COUNT(*) AS invoice_count
FROM reconciliation_results
GROUP BY reconciliation_status
ORDER BY invoice_count DESC;

-- 2. Independent mismatch flag counts
SELECT
  SUM(CASE WHEN missing_ledger THEN 1 ELSE 0 END) AS missing_ledger,
  SUM(CASE WHEN duplicate_invoice THEN 1 ELSE 0 END) AS duplicate_invoice,
  SUM(CASE WHEN amount_mismatch THEN 1 ELSE 0 END) AS amount_mismatch,
  SUM(CASE WHEN tax_mismatch THEN 1 ELSE 0 END) AS tax_mismatch,
  SUM(CASE WHEN gstin_mismatch THEN 1 ELSE 0 END) AS gstin_mismatch,
  SUM(CASE WHEN date_mismatch THEN 1 ELSE 0 END) AS date_mismatch
FROM reconciliation_results;

-- 3. Vendor risk summary
SELECT risk_category, COUNT(*) AS vendors,
       ROUND(AVG(risk_score)::numeric, 2) AS avg_risk_score
FROM vendor_risk_report
GROUP BY risk_category;

-- 4. Highest-risk vendors
SELECT vendor_name, total_invoices, total_exceptions, risk_score, risk_category
FROM vendor_risk_report
ORDER BY risk_score DESC
LIMIT 10;

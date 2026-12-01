# BM Auditor — Invoice & Payment Reconciliation

Reconcile invoices and payments by ID. Detect outstanding, partial, paid and overpaid invoices and unmatched payments. Rejects duplicate IDs. Comma or semicolon CSV, 20,000 records and 2 MB per input. Use one currency and positive amounts. No bank connection or accounting certification.

Inputs: `facturas` CSV columns `id,importe`; `pagos` CSV columns `id_pago,id_factura,importe`. Outputs: `conciliada`, `parcial`, `impaga`, `excedente`, `sin_factura`.

Apify stores input and output; use synthetic or anonymized data for trials. No credentials or external data requests. Verify the sample run before publishing.

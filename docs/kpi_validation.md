# Power BI and PostgreSQL KPI reconciliation

The hidden **99. KPI Validation** page was compared with PostgreSQL for the full simulation (1 January 2024 through 30 September 2026) and for 2025 Q4. The recorded values agreed at the reported display precision.

Run [`06_kpi_validation.sql`](../sql/06_kpi_validation.sql) after creating the [analytical views](../sql/05_analytical_views.sql). The script reproduces the comparisons from `analytics.v_transactions` and `analytics.v_operational_anomalies`. Use the same date period when comparing report values. The SQL uses inclusive starts and exclusive ends for both periods.

| KPI | Full simulation | 2025 Q4 |
| --- | ---: | ---: |
| Total transactions (attempts) | 500,000 | 61,090 |
| Successful transactions | 481,910 | 58,921 |
| Unsuccessful transactions | 18,090 | 2,169 |
| Success rate | 96.382% | — |
| Failure rate | 3.618% | — |
| Successful transaction value | PLN 70,127,874.45 | PLN 8,478,621.33 |
| Average transaction value | PLN 145.520687 | — |
| Average processing time | 714.224934 ms | 720.030185 ms |
| P95 processing time | 1,188 ms | 1,196 ms |
| Detected anomalies | 82 | — |

A dash indicates a metric outside the recorded Power BI comparison for 2025 Q4. The SQL returns all metrics for both windows.

- **Attempts and rates.** Each transaction row is one attempt. A success has `status_id = 1`. Every other status contributes to failures. Both rates use all attempts in the period as the denominator.
- **Value.** The total and average use successful attempts only. Monetary totals are shown to two decimals. The average is retained to six decimals for validation.
- **Latency.** The average and continuous 95th percentile use processing times across all attempts in the period. PostgreSQL calculates P95 with `PERCENTILE_CONT(0.95)` on individual rows.
- **Anomalies.** Count institution-day rows with `anomaly_status = 'ANOMALY'`. The view calculates each institution's baseline over the preceding 30 calendar rows and evaluates the flag before the reporting-period filter is applied.

The Power BI measures use `COUNTROWS` for attempts, `CALCULATE` with `is_successful = TRUE()` for completions, and `DIVIDE` for rates and average successful value. The DAX latency measures use `AVERAGE` and `PERCENTILE.INC` on attempt-level processing time.

All comparisons in this document concern synthetic records. [NBP market reconciliation](data_sources.md) is a separate data quality check.

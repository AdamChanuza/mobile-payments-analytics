-- Compare the full simulation and the 2025 Q4 filter with 99. KPI Validation.
-- Period ends are exclusive. All processing-time metrics use all attempts.
WITH reporting_periods (sort_order, period, start_date, end_date) AS (
    VALUES
        (1, 'Full simulation', DATE '2024-01-01', DATE '2026-10-01'),
        (2, '2025 Q4', DATE '2025-10-01', DATE '2026-01-01')
),
transaction_kpis AS (
    SELECT
        p.sort_order,
        COUNT(t.transaction_id) AS total_transactions,
        COUNT(*) FILTER (WHERE t.is_successful) AS successful_transactions,
        COUNT(*) FILTER (WHERE NOT t.is_successful) AS unsuccessful_transactions,
        ROUND(SUM(t.amount) FILTER (WHERE t.is_successful), 2)
            AS successful_transaction_value_pln,
        ROUND(AVG(t.amount) FILTER (WHERE t.is_successful), 6)
            AS average_transaction_value_pln,
        ROUND(AVG(t.processing_time_ms), 6) AS average_processing_time_ms,
        PERCENTILE_CONT(0.95) WITHIN GROUP (ORDER BY t.processing_time_ms)
            AS p95_processing_time_ms
    FROM reporting_periods AS p
    LEFT JOIN analytics.v_transactions AS t
        ON t.transaction_timestamp >= p.start_date
        AND t.transaction_timestamp < p.end_date
    GROUP BY p.sort_order
),
anomaly_kpis AS (
    SELECT
        p.sort_order,
        COUNT(a.date) AS detected_anomalies
    FROM reporting_periods AS p
    LEFT JOIN analytics.v_operational_anomalies AS a
        ON a.date >= p.start_date
        AND a.date < p.end_date
        AND a.anomaly_status = 'ANOMALY'
    GROUP BY p.sort_order
)
SELECT
    p.period,
    t.total_transactions,
    t.successful_transactions,
    t.unsuccessful_transactions,
    ROUND(100.0 * t.successful_transactions / NULLIF(t.total_transactions, 0), 3)
        AS success_rate_pct,
    ROUND(100.0 * t.unsuccessful_transactions / NULLIF(t.total_transactions, 0), 3)
        AS failure_rate_pct,
    t.successful_transaction_value_pln,
    t.average_transaction_value_pln,
    t.average_processing_time_ms,
    t.p95_processing_time_ms,
    a.detected_anomalies
FROM reporting_periods AS p
JOIN transaction_kpis AS t USING (sort_order)
JOIN anomaly_kpis AS a USING (sort_order)
ORDER BY p.sort_order;

/*
Build reporting views for quarterly NBP statistics, synthetic payment attempts
and institution-day performance.

Author: Adam Chanuza
*/

BEGIN;


-- =========================================================
-- 1. PUBLIC MARKET QUARTERLY OVERVIEW
-- =========================================================

CREATE OR REPLACE VIEW analytics.v_market_quarterly AS

SELECT
    year,
    quarter,

    MAKE_DATE(
        year,
        (quarter - 1) * 3 + 1,
        1
    ) AS quarter_start,

    year || ' Q' || quarter AS year_quarter,

    days_in_period,
    transaction_count,
    transaction_value

FROM market.market_statistics;


-- =========================================================
-- 2. PUBLIC PAYMENT CHANNEL OVERVIEW
-- =========================================================

CREATE OR REPLACE VIEW analytics.v_market_channels AS

SELECT
    year,
    quarter,

    MAKE_DATE(
        year,
        (quarter - 1) * 3 + 1,
        1
    ) AS quarter_start,

    year || ' Q' || quarter AS year_quarter,

    channel_name,
    transaction_count,
    transaction_value

FROM market.market_channels;


-- =========================================================
-- 3. PUBLIC WEEKDAY TRANSACTION SHARES
-- =========================================================

CREATE OR REPLACE VIEW analytics.v_market_weekdays AS

SELECT
    w.year,
    w.quarter,

    MAKE_DATE(
        w.year,
        (w.quarter - 1) * 3 + 1,
        1
    ) AS quarter_start,

    w.weekday_id,
    w.weekday_name,
    w.transaction_share,

    r.validation_passed,

    m.transaction_count AS quarterly_transaction_count,

    w.transaction_share * m.transaction_count
        AS estimated_weekday_transaction_count

FROM market.market_weekdays AS w

JOIN market.weekday_reconciliation AS r
    ON w.year = r.year
    AND w.quarter = r.quarter

JOIN market.market_statistics AS m
    ON w.year = m.year
    AND w.quarter = m.quarter;


-- =========================================================
-- 4. PUBLIC DATA QUALITY OVERVIEW
-- =========================================================

CREATE OR REPLACE VIEW analytics.v_market_data_quality AS

SELECT
    m.year,
    m.quarter,

    MAKE_DATE(
        m.year,
        (m.quarter - 1) * 3 + 1,
        1
    ) AS quarter_start,

    m.count_difference,
    m.value_difference,
    m.count_check,
    m.value_check,
    m.reconciliation_passed,

    w.transaction_share AS total_weekday_share,
    w.difference AS weekday_share_difference,
    w.validation_passed AS weekday_validation_passed,

    (
        m.reconciliation_passed
        AND w.validation_passed
    ) AS all_checks_passed

FROM market.market_reconciliation AS m

JOIN market.weekday_reconciliation AS w
    ON m.year = w.year
    AND m.quarter = w.quarter;


-- =========================================================
-- 5. TRANSACTION FACT VIEW
-- =========================================================

-- Keep one row per attempt and derive the transaction hour and outcome fields.

CREATE OR REPLACE VIEW analytics.v_transactions AS

SELECT
    transaction_id,
    transaction_timestamp,
    date_id,
    channel_id,
    user_id,
    institution_id,
    status_id,
    error_code_id,
    amount,
    currency,
    processing_time_ms,

    EXTRACT(
        HOUR FROM transaction_timestamp
    )::INTEGER AS transaction_hour,

    CASE
        WHEN status_id = 1 THEN TRUE
        ELSE FALSE
    END AS is_successful,

    CASE
        WHEN status_id = 1 THEN amount
        ELSE 0
    END AS successful_amount,

    CASE
        WHEN status_id <> 1 THEN amount
        ELSE 0
    END AS unsuccessful_attempted_amount

FROM synthetic.fact_transactions;


-- =========================================================
-- 6. DAILY INSTITUTION PERFORMANCE
-- =========================================================

CREATE OR REPLACE VIEW analytics.v_daily_institution_performance AS

SELECT
    d.date_id,
    d.date,
    i.institution_id,
    i.institution_name,

    COUNT(t.transaction_id) AS transaction_attempts,

    COUNT(t.transaction_id) FILTER (
        WHERE t.status_id = 1
    ) AS successful_transactions,

    COUNT(t.transaction_id) FILTER (
        WHERE t.status_id <> 1
    ) AS unsuccessful_transactions,

    COUNT(t.transaction_id) FILTER (
        WHERE t.status_id = 4
    ) AS timeout_transactions,

    COALESCE(
        SUM(t.amount) FILTER (
            WHERE t.status_id = 1
        ),
        0
    ) AS successful_transaction_value,

    COUNT(t.transaction_id) FILTER (
        WHERE t.status_id <> 1
    )::NUMERIC
        / NULLIF(COUNT(t.transaction_id), 0)
        AS failure_rate,

    AVG(t.processing_time_ms)
        AS avg_processing_time_ms,

    PERCENTILE_CONT(0.95)
        WITHIN GROUP (
            ORDER BY t.processing_time_ms
        ) AS p95_processing_time_ms

FROM synthetic.dim_institution AS i

CROSS JOIN synthetic.dim_date AS d

LEFT JOIN synthetic.fact_transactions AS t
    ON t.institution_id = i.institution_id
    AND t.date_id = d.date_id

GROUP BY
    d.date_id,
    d.date,
    i.institution_id,
    i.institution_name;


-- =========================================================
-- 7. OPERATIONAL ANOMALY DETECTION
-- =========================================================

CREATE OR REPLACE VIEW analytics.v_operational_anomalies AS

WITH rolling_metrics AS (

    SELECT
        *,

        AVG(failure_rate) OVER (
            PARTITION BY institution_id
            ORDER BY date
            ROWS BETWEEN 30 PRECEDING AND 1 PRECEDING
        ) AS baseline_failure_rate,

        STDDEV_SAMP(failure_rate) OVER (
            PARTITION BY institution_id
            ORDER BY date
            ROWS BETWEEN 30 PRECEDING AND 1 PRECEDING
        ) AS baseline_stddev,

        COUNT(failure_rate) OVER (
            PARTITION BY institution_id
            ORDER BY date
            ROWS BETWEEN 30 PRECEDING AND 1 PRECEDING
        ) AS baseline_days

    FROM analytics.v_daily_institution_performance

),

anomaly_scores AS (

    SELECT
        *,

        (
            failure_rate - baseline_failure_rate
        ) / NULLIF(
            baseline_stddev,
            0
        ) AS failure_z_score

    FROM rolling_metrics

)

-- Round output values for Power BI's PostgreSQL connector.
-- The anomaly flag uses unrounded values, and missing baselines remain NULL.

SELECT
    date_id,
    date,
    institution_id,
    institution_name,
    transaction_attempts,
    unsuccessful_transactions,

    ROUND(
        failure_rate,
        10
    ) AS failure_rate,

    ROUND(
        baseline_failure_rate,
        10
    ) AS baseline_failure_rate,

    ROUND(
        baseline_stddev,
        10
    ) AS baseline_stddev,

    baseline_days,

    ROUND(
        failure_z_score,
        10
    ) AS failure_z_score,

    ROUND(
        avg_processing_time_ms,
        4
    ) AS avg_processing_time_ms,

    p95_processing_time_ms,

    CASE

        WHEN baseline_days < 14
            OR transaction_attempts < 20
            OR failure_z_score IS NULL

        THEN 'INSUFFICIENT_DATA'

        WHEN unsuccessful_transactions >= 3
            AND failure_z_score >= 3

        THEN 'ANOMALY'

        ELSE 'NORMAL'

    END AS anomaly_status

FROM anomaly_scores;


COMMIT;


-- =========================================================
-- 8. VIEW VERIFICATION
-- =========================================================

SELECT
    table_schema,
    table_name,
    table_type

FROM information_schema.tables

WHERE table_schema = 'analytics'
    AND table_type = 'VIEW'

ORDER BY table_name;


-- =========================================================
-- 9. NUMERIC PRECISION AND ANOMALY VERIFICATION
-- =========================================================

SELECT
    date,
    institution_name,
    failure_rate,
    baseline_failure_rate,
    baseline_stddev,
    failure_z_score,
    anomaly_status

FROM analytics.v_operational_anomalies

WHERE anomaly_status = 'ANOMALY'

ORDER BY failure_z_score DESC

LIMIT 10;

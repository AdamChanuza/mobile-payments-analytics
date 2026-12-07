-- Summary checks for the loaded datasets.
SELECT
    COUNT(*) AS transaction_attempts,

    COUNT(*) FILTER (
        WHERE status_id = 1
    ) AS successful_transactions,

    COUNT(*) FILTER (
        WHERE status_id <> 1
    ) AS unsuccessful_transactions,

    ROUND(
        100.0 * COUNT(*) FILTER (WHERE status_id = 1)
        / COUNT(*),
        3
    ) AS success_rate_pct,

    SUM(amount) AS total_attempted_value,

    SUM(amount) FILTER (
        WHERE status_id = 1
    ) AS successful_transaction_value,

    ROUND(
        AVG(amount) FILTER (WHERE status_id = 1),
        2
    ) AS avg_successful_transaction_amount,

    ROUND(
        AVG(processing_time_ms),
        2
    ) AS avg_processing_time_ms,

    COUNT(DISTINCT user_id) AS unique_transacting_users

FROM synthetic.fact_transactions;


-- =========================================================
-- 2. TRANSACTION DATA QUALITY
-- =========================================================

SELECT
    COUNT(*) - COUNT(DISTINCT transaction_id) AS duplicate_ids,
    COUNT(*) FILTER (WHERE amount <= 0) AS invalid_amounts,
    COUNT(*) FILTER (
        WHERE processing_time_ms NOT BETWEEN 50 AND 30000
    ) AS invalid_processing_times
FROM synthetic.fact_transactions;

-- =========================================================
-- 2. TRANSACTION DATA QUALITY
-- =========================================================

SELECT
    COUNT(*) - COUNT(DISTINCT transaction_id) AS duplicate_ids,
    COUNT(*) FILTER (WHERE amount <= 0) AS invalid_amounts,
    COUNT(*) FILTER (
        WHERE processing_time_ms NOT BETWEEN 50 AND 30000
    ) AS invalid_processing_times
FROM synthetic.fact_transactions;


-- =========================================================
-- 4. PUBLIC MARKET DATA QUALITY
-- =========================================================

SELECT
    COUNT(*) AS total_periods,
    COUNT(*) FILTER (
        WHERE reconciliation_passed
    ) AS passed_periods,
    COUNT(*) FILTER (
        WHERE NOT reconciliation_passed
    ) AS failed_periods
FROM market.market_reconciliation;


SELECT
    year,
    quarter,
    ROUND(transaction_share * 100, 4) AS total_share_pct,
    ROUND(difference * 100, 4) AS difference_pp
FROM market.weekday_reconciliation
WHERE NOT validation_passed;
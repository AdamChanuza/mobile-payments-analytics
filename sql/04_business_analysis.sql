
/*
============================================================
Mobile Payments Analytics
Business and Operational Analysis

Author: Adam Chanuza

Purpose:
    Analyze public mobile payment market statistics and
    synthetic transaction-level data using SQL.

Data domains:
    market    - actual public NBP statistics
    synthetic - fictional transaction-level data

Disclaimer:
    Synthetic operational metrics do not represent
    actual BLIK system performance.

============================================================
*/


-- =========================================================
-- PART A: PUBLIC MARKET ANALYSIS
-- =========================================================


-- =========================================================
-- 1. QUARTERLY MARKET GROWTH
-- =========================================================

-- Business question:
-- How quickly is the mobile payment market growing?
--
-- Calculate quarter-over-quarter and year-over-year
-- transaction volume growth.

WITH quarterly_growth AS (

    SELECT
        year,
        quarter,
        transaction_count,
        transaction_value,

        LAG(transaction_count, 1) OVER (
            ORDER BY year, quarter
        ) AS previous_quarter_count,

        LAG(transaction_count, 4) OVER (
            ORDER BY year, quarter
        ) AS previous_year_count,

        LAG(transaction_value, 4) OVER (
            ORDER BY year, quarter
        ) AS previous_year_value

    FROM market.market_statistics

)

SELECT
    year,
    quarter,
    transaction_count,
    transaction_value,

    ROUND(
        transaction_value
        / NULLIF(transaction_count, 0),
        2
    ) AS avg_transaction_value,

    ROUND(
        100.0 * (
            transaction_count - previous_quarter_count
        ) / NULLIF(previous_quarter_count, 0),
        2
    ) AS volume_qoq_growth_pct,

    ROUND(
        100.0 * (
            transaction_count - previous_year_count
        ) / NULLIF(previous_year_count, 0),
        2
    ) AS volume_yoy_growth_pct,

    ROUND(
        100.0 * (
            transaction_value - previous_year_value
        ) / NULLIF(previous_year_value, 0),
        2
    ) AS value_yoy_growth_pct

FROM quarterly_growth

ORDER BY year, quarter;


-- =========================================================
-- 2. PAYMENT CHANNEL MARKET SHARE
-- =========================================================

-- Business question:
-- Which payment channels contribute most to market volume
-- and how has the payment structure changed over time?

SELECT
    c.year,
    c.quarter,
    c.channel_name,
    c.transaction_count,
    c.transaction_value,

    ROUND(
        100.0 * c.transaction_count
        / NULLIF(m.transaction_count, 0),
        2
    ) AS volume_share_pct,

    ROUND(
        100.0 * c.transaction_value
        / NULLIF(m.transaction_value, 0),
        2
    ) AS value_share_pct,

    ROUND(
        c.transaction_value
        / NULLIF(c.transaction_count, 0),
        2
    ) AS avg_transaction_value

FROM market.market_channels AS c

JOIN market.market_statistics AS m
    ON c.year = m.year
    AND c.quarter = m.quarter

ORDER BY
    c.year,
    c.quarter,
    c.transaction_count DESC NULLS LAST;


-- =========================================================
-- 3. LATEST QUARTER CHANNEL RANKING
-- =========================================================

-- Business question:
-- Which channels dominate the latest available quarter?

WITH latest_period AS (

    SELECT
        year,
        quarter

    FROM market.market_statistics

    ORDER BY year DESC, quarter DESC

    LIMIT 1

)

SELECT
    c.year,
    c.quarter,
    c.channel_name,
    c.transaction_count,
    c.transaction_value,

    RANK() OVER (
        ORDER BY c.transaction_count DESC NULLS LAST
    ) AS volume_rank,

    RANK() OVER (
        ORDER BY c.transaction_value DESC NULLS LAST
    ) AS value_rank

FROM market.market_channels AS c

JOIN latest_period AS p
    ON c.year = p.year
    AND c.quarter = p.quarter

WHERE c.transaction_count IS NOT NULL

ORDER BY volume_rank;


-- =========================================================
-- 4. CONTACTLESS PAYMENT ADOPTION
-- =========================================================

-- Business question:
-- How has the adoption of contactless payments evolved?

SELECT
    c.year,
    c.quarter,
    c.transaction_count,
    c.transaction_value,

    ROUND(
        100.0 * c.transaction_count
        / NULLIF(m.transaction_count, 0),
        2
    ) AS contactless_volume_share_pct

FROM market.market_channels AS c

JOIN market.market_statistics AS m
    ON c.year = m.year
    AND c.quarter = m.quarter

WHERE c.channel_name = 'POS Contactless'
    AND c.transaction_count IS NOT NULL

ORDER BY c.year, c.quarter;


-- =========================================================
-- 5. WEEKDAY TRANSACTION PATTERNS
-- =========================================================

-- Business question:
-- Which weekdays account for the highest transaction shares?
--
-- Exclude quarters that failed weekday reconciliation.
-- Calculate a transaction-volume-weighted average share.

SELECT
    w.weekday_id,
    w.weekday_name,

    COUNT(*) AS analyzed_quarters,

    ROUND(
        100.0 * SUM(
            w.transaction_share * m.transaction_count
        ) / NULLIF(SUM(m.transaction_count), 0),
        4
    ) AS weighted_transaction_share_pct

FROM market.market_weekdays AS w

JOIN market.weekday_reconciliation AS r
    ON w.year = r.year
    AND w.quarter = r.quarter

JOIN market.market_statistics AS m
    ON w.year = m.year
    AND w.quarter = m.quarter

WHERE r.validation_passed = TRUE

GROUP BY
    w.weekday_id,
    w.weekday_name

ORDER BY w.weekday_id;


-- =========================================================
-- PART B: SYNTHETIC TRANSACTION ANALYSIS
-- =========================================================


-- =========================================================
-- 6. OVERALL BUSINESS KPIs
-- =========================================================

-- Business question:
-- What are the overall transaction volume, value
-- and operational success indicators?

SELECT
    COUNT(*) AS transaction_attempts,

    COUNT(*) FILTER (
        WHERE status_id = 1
    ) AS successful_transactions,

    COUNT(*) FILTER (
        WHERE status_id <> 1
    ) AS unsuccessful_transactions,

    ROUND(
        100.0 * COUNT(*) FILTER (
            WHERE status_id = 1
        ) / NULLIF(COUNT(*), 0),
        3
    ) AS success_rate_pct,

    ROUND(
        100.0 * COUNT(*) FILTER (
            WHERE status_id <> 1
        ) / NULLIF(COUNT(*), 0),
        3
    ) AS failure_rate_pct,

    SUM(amount) AS total_attempted_value,

    SUM(amount) FILTER (
        WHERE status_id = 1
    ) AS successful_transaction_value,

    ROUND(
        AVG(amount) FILTER (
            WHERE status_id = 1
        ),
        2
    ) AS avg_successful_transaction_value,

    COUNT(DISTINCT user_id) AS unique_transacting_users

FROM synthetic.fact_transactions;


-- =========================================================
-- 7. MONTHLY TRANSACTION TREND
-- =========================================================

-- Business question:
-- How are transaction volume and value changing over time?

WITH monthly_metrics AS (

    SELECT
        DATE_TRUNC(
            'month',
            transaction_timestamp
        )::DATE AS month_start,

        COUNT(*) AS transaction_attempts,

        COUNT(*) FILTER (
            WHERE status_id = 1
        ) AS successful_transactions,

        SUM(amount) FILTER (
            WHERE status_id = 1
        ) AS successful_transaction_value

    FROM synthetic.fact_transactions

    GROUP BY 1

),

monthly_comparison AS (

    SELECT
        *,

        LAG(transaction_attempts, 1) OVER (
            ORDER BY month_start
        ) AS previous_month_attempts,

        LAG(transaction_attempts, 12) OVER (
            ORDER BY month_start
        ) AS previous_year_attempts

    FROM monthly_metrics

)

SELECT
    month_start,
    transaction_attempts,
    successful_transactions,
    successful_transaction_value,

    ROUND(
        100.0 * successful_transactions
        / NULLIF(transaction_attempts, 0),
        2
    ) AS success_rate_pct,

    ROUND(
        100.0 * (
            transaction_attempts - previous_month_attempts
        ) / NULLIF(previous_month_attempts, 0),
        2
    ) AS volume_mom_growth_pct,

    ROUND(
        100.0 * (
            transaction_attempts - previous_year_attempts
        ) / NULLIF(previous_year_attempts, 0),
        2
    ) AS volume_yoy_growth_pct

FROM monthly_comparison

ORDER BY month_start;


-- =========================================================
-- 8. PAYMENT CHANNEL PERFORMANCE
-- =========================================================

-- Business question:
-- Which channels generate the highest transaction volume
-- and which demonstrate the best operational performance?

SELECT
    c.channel_name,
    c.channel_group,

    COUNT(*) AS transaction_attempts,

    COUNT(*) FILTER (
        WHERE t.status_id = 1
    ) AS successful_transactions,

    SUM(t.amount) FILTER (
        WHERE t.status_id = 1
    ) AS successful_transaction_value,

    ROUND(
        AVG(t.amount) FILTER (
            WHERE t.status_id = 1
        ),
        2
    ) AS avg_successful_transaction_value,

    ROUND(
        100.0 * COUNT(*) FILTER (
            WHERE t.status_id = 1
        ) / NULLIF(COUNT(*), 0),
        2
    ) AS success_rate_pct,

    ROUND(
        AVG(t.processing_time_ms),
        2
    ) AS avg_processing_time_ms

FROM synthetic.fact_transactions AS t

JOIN synthetic.dim_channel AS c
    ON t.channel_id = c.channel_id

GROUP BY
    c.channel_name,
    c.channel_group

ORDER BY transaction_attempts DESC;


-- =========================================================
-- 9. FINANCIAL INSTITUTION PERFORMANCE RANKING
-- =========================================================

-- Business question:
-- Which fictional institutions demonstrate the highest
-- transaction success rates and lowest processing times?

WITH institution_metrics AS (

    SELECT
        i.institution_id,
        i.institution_name,
        i.institution_segment,

        COUNT(*) AS transaction_attempts,

        COUNT(*) FILTER (
            WHERE t.status_id <> 1
        ) AS unsuccessful_transactions,

        100.0 * COUNT(*) FILTER (
            WHERE t.status_id = 1
        ) / NULLIF(COUNT(*), 0) AS success_rate_pct,

        AVG(
            t.processing_time_ms
        ) AS avg_processing_time_ms,

        PERCENTILE_CONT(0.95)
            WITHIN GROUP (
                ORDER BY t.processing_time_ms
            ) AS p95_processing_time_ms

    FROM synthetic.fact_transactions AS t

    JOIN synthetic.dim_institution AS i
        ON t.institution_id = i.institution_id

    GROUP BY
        i.institution_id,
        i.institution_name,
        i.institution_segment

)

SELECT
    institution_name,
    institution_segment,
    transaction_attempts,
    unsuccessful_transactions,

    ROUND(success_rate_pct, 2) AS success_rate_pct,

    ROUND(
        avg_processing_time_ms,
        2
    ) AS avg_processing_time_ms,

    ROUND(
        p95_processing_time_ms::NUMERIC,
        2
    ) AS p95_processing_time_ms,

    RANK() OVER (
        ORDER BY success_rate_pct DESC
    ) AS success_rate_rank,

    DENSE_RANK() OVER (
        ORDER BY avg_processing_time_ms ASC
    ) AS processing_time_rank

FROM institution_metrics

ORDER BY success_rate_rank;


-- =========================================================
-- 10. TRANSACTION FAILURE ROOT CAUSE ANALYSIS
-- =========================================================

-- Business question:
-- What are the most common causes of unsuccessful
-- transaction attempts?

WITH error_metrics AS (

    SELECT
        e.error_name,
        s.status_name,

        COUNT(*) AS unsuccessful_transactions,

        SUM(t.amount) AS unsuccessful_attempted_value

    FROM synthetic.fact_transactions AS t

    JOIN synthetic.dim_error_code AS e
        ON t.error_code_id = e.error_code_id

    JOIN synthetic.dim_status AS s
        ON t.status_id = s.status_id

    WHERE t.status_id <> 1

    GROUP BY
        e.error_name,
        s.status_name

)

SELECT
    error_name,
    status_name,
    unsuccessful_transactions,
    unsuccessful_attempted_value,

    ROUND(
        100.0 * unsuccessful_transactions
        / NULLIF(
            SUM(unsuccessful_transactions) OVER (),
            0
        ),
        2
    ) AS share_of_failures_pct,

    RANK() OVER (
        ORDER BY unsuccessful_transactions DESC
    ) AS failure_rank

FROM error_metrics

ORDER BY failure_rank;


-- =========================================================
-- 11. PROCESSING TIME DISTRIBUTION
-- =========================================================

-- Business question:
-- What is the distribution of processing times?
--
-- Compare average, median, P95 and P99 latency.

SELECT
    COUNT(*) AS transaction_attempts,

    MIN(processing_time_ms) AS min_latency_ms,

    ROUND(
        AVG(processing_time_ms),
        2
    ) AS avg_latency_ms,

    ROUND(
        PERCENTILE_CONT(0.50)
            WITHIN GROUP (
                ORDER BY processing_time_ms
            )::NUMERIC,
        2
    ) AS median_latency_ms,

    ROUND(
        PERCENTILE_CONT(0.95)
            WITHIN GROUP (
                ORDER BY processing_time_ms
            )::NUMERIC,
        2
    ) AS p95_latency_ms,

    ROUND(
        PERCENTILE_CONT(0.99)
            WITHIN GROUP (
                ORDER BY processing_time_ms
            )::NUMERIC,
        2
    ) AS p99_latency_ms,

    MAX(processing_time_ms) AS max_latency_ms

FROM synthetic.fact_transactions;


-- =========================================================
-- 12. HOURLY TRANSACTION ACTIVITY
-- =========================================================

-- Business question:
-- When is transaction traffic highest during the day?

SELECT
    EXTRACT(
        HOUR FROM transaction_timestamp
    )::INTEGER AS transaction_hour,

    COUNT(*) AS transaction_attempts,

    ROUND(
        100.0 * COUNT(*) FILTER (
            WHERE status_id = 1
        ) / NULLIF(COUNT(*), 0),
        2
    ) AS success_rate_pct,

    ROUND(
        AVG(processing_time_ms),
        2
    ) AS avg_processing_time_ms

FROM synthetic.fact_transactions

GROUP BY 1

ORDER BY transaction_hour;


-- =========================================================
-- 13. WEEKDAY AND HOURLY ACTIVITY
-- =========================================================

-- Business question:
-- Which combinations of weekdays and hours generate
-- the highest transaction demand?
--
-- Suitable for heatmap visualization.

SELECT
    d.weekday_id,
    d.weekday_name,

    EXTRACT(
        HOUR FROM t.transaction_timestamp
    )::INTEGER AS transaction_hour,

    COUNT(*) AS transaction_attempts,

    ROUND(
        100.0 * COUNT(*) FILTER (
            WHERE t.status_id <> 1
        ) / NULLIF(COUNT(*), 0),
        2
    ) AS failure_rate_pct,

    ROUND(
        AVG(t.processing_time_ms),
        2
    ) AS avg_processing_time_ms

FROM synthetic.fact_transactions AS t

JOIN synthetic.dim_date AS d
    ON t.date_id = d.date_id

GROUP BY
    d.weekday_id,
    d.weekday_name,
    EXTRACT(HOUR FROM t.transaction_timestamp)

ORDER BY
    d.weekday_id,
    transaction_hour;


-- =========================================================
-- 14. USER SEGMENT ANALYSIS
-- =========================================================

-- Business question:
-- Which user segments generate the highest engagement
-- and successful transaction value?
--
-- Registered users without transactions are preserved
-- using a LEFT JOIN.

WITH user_metrics AS (

    SELECT
        u.user_id,
        u.user_segment,

        COUNT(t.transaction_id) AS transaction_attempts,

        COUNT(t.transaction_id) FILTER (
            WHERE t.status_id = 1
        ) AS successful_transactions,

        COALESCE(
            SUM(t.amount) FILTER (
                WHERE t.status_id = 1
            ),
            0
        ) AS successful_transaction_value

    FROM synthetic.dim_user AS u

    LEFT JOIN synthetic.fact_transactions AS t
        ON u.user_id = t.user_id

    GROUP BY
        u.user_id,
        u.user_segment

)

SELECT
    user_segment,

    COUNT(*) AS registered_users,

    COUNT(*) FILTER (
        WHERE transaction_attempts > 0
    ) AS transacting_users,

    SUM(transaction_attempts) AS transaction_attempts,

    SUM(successful_transactions) AS successful_transactions,

    SUM(successful_transaction_value)
        AS successful_transaction_value,

    ROUND(
        AVG(transaction_attempts),
        2
    ) AS avg_attempts_per_registered_user,

    ROUND(
        100.0 * COUNT(*) FILTER (
            WHERE transaction_attempts > 0
        ) / NULLIF(COUNT(*), 0),
        2
    ) AS transacting_user_share_pct

FROM user_metrics

GROUP BY user_segment

ORDER BY transaction_attempts DESC;


-- =========================================================
-- 15. OPERATIONAL PERFORMANCE ANOMALIES
-- =========================================================

-- Business question:
-- Can unusual failure rates be detected using historical
-- rolling statistics?
--
-- Compare each institution's daily failure rate against
-- its preceding 30 calendar days.
--
-- A three-standard-deviation threshold is used as
-- an exploratory anomaly detection rule.

WITH daily_metrics AS (

    SELECT
        i.institution_id,
        i.institution_name,
        d.date,

        COUNT(t.transaction_id) AS transaction_attempts,

        COUNT(t.transaction_id) FILTER (
            WHERE t.status_id <> 1
        ) AS unsuccessful_transactions,

        100.0 * COUNT(t.transaction_id) FILTER (
            WHERE t.status_id <> 1
        ) / NULLIF(
            COUNT(t.transaction_id),
            0
        ) AS failure_rate_pct,

        AVG(
            t.processing_time_ms
        ) AS avg_processing_time_ms

    FROM synthetic.dim_institution AS i

    CROSS JOIN synthetic.dim_date AS d

    LEFT JOIN synthetic.fact_transactions AS t
        ON t.institution_id = i.institution_id
        AND t.date_id = d.date_id

    GROUP BY
        i.institution_id,
        i.institution_name,
        d.date

),

rolling_metrics AS (

    SELECT
        *,

        AVG(failure_rate_pct) OVER (
            PARTITION BY institution_id
            ORDER BY date
            ROWS BETWEEN 30 PRECEDING AND 1 PRECEDING
        ) AS historical_avg_failure_rate,

        STDDEV_SAMP(failure_rate_pct) OVER (
            PARTITION BY institution_id
            ORDER BY date
            ROWS BETWEEN 30 PRECEDING AND 1 PRECEDING
        ) AS historical_failure_stddev,

        COUNT(failure_rate_pct) OVER (
            PARTITION BY institution_id
            ORDER BY date
            ROWS BETWEEN 30 PRECEDING AND 1 PRECEDING
        ) AS baseline_days

    FROM daily_metrics

),

anomaly_scores AS (

    SELECT
        *,

        (
            failure_rate_pct
            - historical_avg_failure_rate
        ) / NULLIF(
            historical_failure_stddev,
            0
        ) AS failure_z_score

    FROM rolling_metrics

)

SELECT
    date,
    institution_name,
    transaction_attempts,
    unsuccessful_transactions,

    ROUND(
        failure_rate_pct,
        2
    ) AS failure_rate_pct,

    ROUND(
        historical_avg_failure_rate,
        2
    ) AS baseline_failure_rate_pct,

    ROUND(
        failure_z_score,
        2
    ) AS failure_z_score,

    ROUND(
        avg_processing_time_ms,
        2
    ) AS avg_processing_time_ms

FROM anomaly_scores

WHERE baseline_days >= 14
    AND transaction_attempts >= 20
    AND unsuccessful_transactions >= 3
    AND failure_z_score >= 3

ORDER BY failure_z_score DESC;

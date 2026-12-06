
/*
============================================================
Mobile Payments Analytics
Database Schema Definition

Author: Adam Chanuza

Purpose:
    Create database schemas, analytical tables,
    primary keys, foreign keys, constraints and indexes.

Database:
    PostgreSQL

Data domains:
    market    - public NBP statistics
    synthetic - simulated transaction-level data
    analytics - analytical SQL views

============================================================
*/


BEGIN;


-- =========================================================
-- 1. DATABASE SCHEMAS
-- =========================================================

CREATE SCHEMA IF NOT EXISTS market;

CREATE SCHEMA IF NOT EXISTS synthetic;

CREATE SCHEMA IF NOT EXISTS analytics;


-- =========================================================
-- 2. PUBLIC MARKET DATA TABLES
-- =========================================================


-- ---------------------------------------------------------
-- 2.1. Quarterly market statistics
-- Granularity: one record per quarter
-- ---------------------------------------------------------

CREATE TABLE IF NOT EXISTS market.market_statistics (

    year SMALLINT NOT NULL,
    quarter SMALLINT NOT NULL,
    days_in_period SMALLINT NOT NULL,
    transaction_count BIGINT NOT NULL,
    transaction_value NUMERIC(18, 2) NOT NULL,

    PRIMARY KEY (year, quarter),

    CHECK (quarter BETWEEN 1 AND 4),
    CHECK (days_in_period BETWEEN 90 AND 92),
    CHECK (transaction_count >= 0),
    CHECK (transaction_value >= 0)

);


-- ---------------------------------------------------------
-- 2.2. Quarterly payment channel statistics
-- Granularity: one record per quarter and channel
-- ---------------------------------------------------------

CREATE TABLE IF NOT EXISTS market.market_channels (

    year SMALLINT NOT NULL,
    quarter SMALLINT NOT NULL,
    channel_name VARCHAR(50) NOT NULL,
    transaction_count BIGINT,
    transaction_value NUMERIC(18, 2),

    PRIMARY KEY (year, quarter, channel_name),

    FOREIGN KEY (year, quarter)
        REFERENCES market.market_statistics (year, quarter),

    CHECK (quarter BETWEEN 1 AND 4),
    CHECK (transaction_count >= 0),
    CHECK (transaction_value >= 0)

);


-- ---------------------------------------------------------
-- 2.3. Quarterly weekday transaction shares
-- Granularity: one record per quarter and weekday
-- ---------------------------------------------------------

CREATE TABLE IF NOT EXISTS market.market_weekdays (

    year SMALLINT NOT NULL,
    quarter SMALLINT NOT NULL,
    weekday_id SMALLINT NOT NULL,
    weekday_name VARCHAR(15) NOT NULL,
    transaction_share NUMERIC(18, 12) NOT NULL,

    PRIMARY KEY (year, quarter, weekday_id),

    FOREIGN KEY (year, quarter)
        REFERENCES market.market_statistics (year, quarter),

    CHECK (quarter BETWEEN 1 AND 4),
    CHECK (weekday_id BETWEEN 1 AND 7),
    CHECK (transaction_share BETWEEN 0 AND 1)

);


-- =========================================================
-- 3. PUBLIC DATA QUALITY TABLES
-- =========================================================


-- ---------------------------------------------------------
-- 3.1. Transaction reconciliation results
-- ---------------------------------------------------------

CREATE TABLE IF NOT EXISTS market.market_reconciliation (

    year SMALLINT NOT NULL,
    quarter SMALLINT NOT NULL,
    days_in_period SMALLINT NOT NULL,

    transaction_count_total BIGINT NOT NULL,
    transaction_value_total NUMERIC(18, 2) NOT NULL,

    transaction_count_channels BIGINT NOT NULL,
    transaction_value_channels NUMERIC(18, 2) NOT NULL,

    count_difference BIGINT NOT NULL,
    value_difference NUMERIC(18, 2) NOT NULL,

    count_check BOOLEAN NOT NULL,
    value_check BOOLEAN NOT NULL,
    reconciliation_passed BOOLEAN NOT NULL,

    PRIMARY KEY (year, quarter),

    FOREIGN KEY (year, quarter)
        REFERENCES market.market_statistics (year, quarter)

);


-- ---------------------------------------------------------
-- 3.2. Weekday share reconciliation results
-- ---------------------------------------------------------

CREATE TABLE IF NOT EXISTS market.weekday_reconciliation (

    year SMALLINT NOT NULL,
    quarter SMALLINT NOT NULL,
    transaction_share NUMERIC(18, 12) NOT NULL,
    difference NUMERIC(18, 12) NOT NULL,
    validation_passed BOOLEAN NOT NULL,

    PRIMARY KEY (year, quarter),

    FOREIGN KEY (year, quarter)
        REFERENCES market.market_statistics (year, quarter)

);


-- =========================================================
-- 4. SYNTHETIC DIMENSION TABLES
-- =========================================================


-- ---------------------------------------------------------
-- 4.1. Payment channel dimension
-- ---------------------------------------------------------

CREATE TABLE IF NOT EXISTS synthetic.dim_channel (

    channel_id SMALLINT PRIMARY KEY,
    channel_name VARCHAR(50) NOT NULL UNIQUE,
    channel_group VARCHAR(30) NOT NULL

);


-- ---------------------------------------------------------
-- 4.2. Transaction status dimension
-- ---------------------------------------------------------

CREATE TABLE IF NOT EXISTS synthetic.dim_status (

    status_id SMALLINT PRIMARY KEY,
    status_name VARCHAR(30) NOT NULL UNIQUE,
    is_successful BOOLEAN NOT NULL

);


-- ---------------------------------------------------------
-- 4.3. Transaction error code dimension
-- ---------------------------------------------------------

CREATE TABLE IF NOT EXISTS synthetic.dim_error_code (

    error_code_id SMALLINT PRIMARY KEY,
    error_name VARCHAR(100) NOT NULL UNIQUE

);


-- ---------------------------------------------------------
-- 4.4. Date dimension
-- ---------------------------------------------------------

CREATE TABLE IF NOT EXISTS synthetic.dim_date (

    date_id INTEGER PRIMARY KEY,
    date DATE NOT NULL UNIQUE,
    year SMALLINT NOT NULL,
    quarter SMALLINT NOT NULL,
    month SMALLINT NOT NULL,
    month_name VARCHAR(15) NOT NULL,
    day SMALLINT NOT NULL,
    iso_year SMALLINT NOT NULL,
    week_number SMALLINT NOT NULL,
    weekday_id SMALLINT NOT NULL,
    weekday_name VARCHAR(15) NOT NULL,
    is_weekend BOOLEAN NOT NULL,
    year_month VARCHAR(7) NOT NULL,
    year_quarter VARCHAR(7) NOT NULL,

    CHECK (quarter BETWEEN 1 AND 4),
    CHECK (month BETWEEN 1 AND 12),
    CHECK (day BETWEEN 1 AND 31),
    CHECK (week_number BETWEEN 1 AND 53),
    CHECK (weekday_id BETWEEN 1 AND 7)

);


-- ---------------------------------------------------------
-- 4.5. Financial institution dimension
-- ---------------------------------------------------------

CREATE TABLE IF NOT EXISTS synthetic.dim_institution (

    institution_id SMALLINT PRIMARY KEY,
    institution_name VARCHAR(100) NOT NULL UNIQUE,
    institution_type VARCHAR(50) NOT NULL,
    institution_segment VARCHAR(20) NOT NULL,

    CHECK (
        institution_segment IN (
            'Large',
            'Medium',
            'Small'
        )
    )

);


-- ---------------------------------------------------------
-- 4.6. User dimension
-- ---------------------------------------------------------

CREATE TABLE IF NOT EXISTS synthetic.dim_user (

    user_id INTEGER PRIMARY KEY,
    institution_id SMALLINT NOT NULL,
    registration_date DATE NOT NULL,
    age_group VARCHAR(20) NOT NULL,
    user_segment VARCHAR(20) NOT NULL,

    FOREIGN KEY (institution_id)
        REFERENCES synthetic.dim_institution (institution_id),

    UNIQUE (user_id, institution_id),

    CHECK (
        age_group IN (
            '18-24',
            '25-34',
            '35-44',
            '45-54',
            '55+'
        )
    ),

    CHECK (
        user_segment IN (
            'Casual',
            'Regular',
            'Heavy'
        )
    )

);


-- =========================================================
-- 5. SYNTHETIC TRANSACTION FACT TABLE
-- Granularity: one record per transaction attempt
-- =========================================================

CREATE TABLE IF NOT EXISTS synthetic.fact_transactions (

    transaction_id BIGINT PRIMARY KEY,
    transaction_timestamp TIMESTAMP NOT NULL,
    date_id INTEGER NOT NULL,
    channel_id SMALLINT NOT NULL,
    user_id INTEGER NOT NULL,
    institution_id SMALLINT NOT NULL,
    status_id SMALLINT NOT NULL,
    amount NUMERIC(12, 2) NOT NULL,
    currency CHAR(3) NOT NULL,
    processing_time_ms INTEGER NOT NULL,
    error_code_id SMALLINT NOT NULL,


    -- Foreign key relationships

    FOREIGN KEY (date_id)
        REFERENCES synthetic.dim_date (date_id),

    FOREIGN KEY (channel_id)
        REFERENCES synthetic.dim_channel (channel_id),

    FOREIGN KEY (user_id)
        REFERENCES synthetic.dim_user (user_id),

    FOREIGN KEY (institution_id)
        REFERENCES synthetic.dim_institution (institution_id),

    FOREIGN KEY (status_id)
        REFERENCES synthetic.dim_status (status_id),

    FOREIGN KEY (error_code_id)
        REFERENCES synthetic.dim_error_code (error_code_id),

    -- Ensure that the transaction institution
    -- matches the institution assigned to the user.

    FOREIGN KEY (user_id, institution_id)
        REFERENCES synthetic.dim_user (user_id, institution_id),


    -- Transaction validity constraints

    CHECK (amount > 0),

    CHECK (currency = 'PLN'),

    CHECK (processing_time_ms BETWEEN 50 AND 30000),

    CHECK (
        transaction_timestamp >= TIMESTAMP '2024-01-01'
        AND
        transaction_timestamp < TIMESTAMP '2026-10-01'
    ),


    -- Ensure date key consistency.

    CHECK (
        date_id =
            EXTRACT(YEAR FROM transaction_timestamp)::INTEGER * 10000
            + EXTRACT(MONTH FROM transaction_timestamp)::INTEGER * 100
            + EXTRACT(DAY FROM transaction_timestamp)::INTEGER
    ),


    -- Transaction status and error code consistency.

    CHECK (
        (status_id = 1 AND error_code_id = 0)
        OR
        (status_id = 2 AND error_code_id IN (1, 2, 3))
        OR
        (status_id = 3 AND error_code_id = 5)
        OR
        (status_id = 4 AND error_code_id = 4)
        OR
        (status_id = 5 AND error_code_id = 6)
    ),


    -- Timeout processing time validation.

    CHECK (
        status_id <> 4
        OR processing_time_ms >= 10000
    )

);


-- =========================================================
-- 6. DATABASE INDEXES
-- =========================================================


-- ---------------------------------------------------------
-- 6.1. Public market data indexes
-- ---------------------------------------------------------

CREATE INDEX IF NOT EXISTS idx_market_channels_name
    ON market.market_channels (channel_name);


-- ---------------------------------------------------------
-- 6.2. Synthetic transaction indexes
-- ---------------------------------------------------------

CREATE INDEX IF NOT EXISTS idx_transactions_date
    ON synthetic.fact_transactions (date_id);

CREATE INDEX IF NOT EXISTS idx_transactions_timestamp
    ON synthetic.fact_transactions (transaction_timestamp);

CREATE INDEX IF NOT EXISTS idx_transactions_channel
    ON synthetic.fact_transactions (channel_id);

CREATE INDEX IF NOT EXISTS idx_transactions_user
    ON synthetic.fact_transactions (user_id);

CREATE INDEX IF NOT EXISTS idx_transactions_institution
    ON synthetic.fact_transactions (institution_id);

CREATE INDEX IF NOT EXISTS idx_transactions_status
    ON synthetic.fact_transactions (status_id);

CREATE INDEX IF NOT EXISTS idx_transactions_error
    ON synthetic.fact_transactions (error_code_id);


-- ---------------------------------------------------------
-- 6.3. Composite indexes for analytical queries
-- ---------------------------------------------------------

CREATE INDEX IF NOT EXISTS idx_transactions_institution_date
    ON synthetic.fact_transactions (institution_id, date_id);

CREATE INDEX IF NOT EXISTS idx_transactions_channel_date
    ON synthetic.fact_transactions (channel_id, date_id);

CREATE INDEX IF NOT EXISTS idx_users_institution
    ON synthetic.dim_user (institution_id);


-- =========================================================
-- 7. DATABASE METADATA
-- =========================================================

COMMENT ON SCHEMA market IS
    'Public aggregated BLIK statistics published by NBP.';

COMMENT ON SCHEMA synthetic IS
    'Fictional transaction-level data for analytical demonstrations.';

COMMENT ON SCHEMA analytics IS
    'SQL views supporting business intelligence and reporting.';

COMMENT ON TABLE synthetic.fact_transactions IS
    'Synthetic payment attempts. One record represents one transaction attempt.';

COMMENT ON COLUMN synthetic.fact_transactions.amount IS
    'Attempted transaction amount in PLN, including unsuccessful attempts.';

COMMENT ON COLUMN synthetic.fact_transactions.processing_time_ms IS
    'Simulated processing time in milliseconds.';


COMMIT;


-- =========================================================
-- 8. SCHEMA VERIFICATION
-- =========================================================

SELECT
    table_schema,
    table_name,
    table_type
FROM information_schema.tables
WHERE table_schema IN (
    'market',
    'synthetic',
    'analytics'
)
ORDER BY
    table_schema,
    table_name;

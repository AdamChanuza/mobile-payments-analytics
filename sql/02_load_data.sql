
/*
============================================================
Mobile Payments Analytics
Database Data Import

Author: Adam Chanuza

Purpose:
    Import public market statistics and synthetic transaction
    datasets into PostgreSQL using client-side file access.

Execution:
    Run using psql from the project root directory.

Prerequisites:
    - Execute 01_create_schema.sql.
    - Generate all CSV files using Python scripts.
    - Target tables must be empty.

============================================================
*/

\set ON_ERROR_STOP on

BEGIN;


-- =========================================================
-- 1. IMPORT PUBLIC MARKET DATA
-- =========================================================

\echo Importing public market statistics...

\copy market.market_statistics FROM 'data/processed/market_statistics.csv' WITH (FORMAT CSV, HEADER TRUE, ENCODING 'UTF8')

\copy market.market_channels FROM 'data/processed/market_channels.csv' WITH (FORMAT CSV, HEADER TRUE, ENCODING 'UTF8')

\copy market.market_weekdays FROM 'data/processed/market_weekdays.csv' WITH (FORMAT CSV, HEADER TRUE, ENCODING 'UTF8')


-- =========================================================
-- 2. IMPORT PUBLIC DATA QUALITY RESULTS
-- =========================================================

\echo Importing public data quality results...

\copy market.market_reconciliation FROM 'data/processed/market_reconciliation.csv' WITH (FORMAT CSV, HEADER TRUE, ENCODING 'UTF8')

\copy market.weekday_reconciliation FROM 'data/processed/weekday_reconciliation.csv' WITH (FORMAT CSV, HEADER TRUE, ENCODING 'UTF8')


-- =========================================================
-- 3. IMPORT SYNTHETIC DIMENSION TABLES
-- =========================================================

\echo Importing synthetic dimensions...

\copy synthetic.dim_channel FROM 'data/synthetic/dim_channel.csv' WITH (FORMAT CSV, HEADER TRUE, ENCODING 'UTF8')

\copy synthetic.dim_status FROM 'data/synthetic/dim_status.csv' WITH (FORMAT CSV, HEADER TRUE, ENCODING 'UTF8')

\copy synthetic.dim_error_code FROM 'data/synthetic/dim_error_code.csv' WITH (FORMAT CSV, HEADER TRUE, ENCODING 'UTF8')

\copy synthetic.dim_date FROM 'data/synthetic/dim_date.csv' WITH (FORMAT CSV, HEADER TRUE, ENCODING 'UTF8')

\copy synthetic.dim_institution FROM 'data/synthetic/dim_institution.csv' WITH (FORMAT CSV, HEADER TRUE, ENCODING 'UTF8')

\copy synthetic.dim_user FROM 'data/synthetic/dim_user.csv' WITH (FORMAT CSV, HEADER TRUE, ENCODING 'UTF8')


-- =========================================================
-- 4. IMPORT SYNTHETIC TRANSACTION FACT TABLE
-- =========================================================

\echo Importing 500,000 synthetic transaction attempts...

\copy synthetic.fact_transactions FROM 'data/synthetic/fact_transactions.csv' WITH (FORMAT CSV, HEADER TRUE, ENCODING 'UTF8')


-- =========================================================
-- 5. UPDATE DATABASE STATISTICS
-- =========================================================

\echo Updating database statistics...

ANALYZE market.market_statistics;
ANALYZE market.market_channels;
ANALYZE market.market_weekdays;
ANALYZE market.market_reconciliation;
ANALYZE market.weekday_reconciliation;

ANALYZE synthetic.dim_channel;
ANALYZE synthetic.dim_status;
ANALYZE synthetic.dim_error_code;
ANALYZE synthetic.dim_date;
ANALYZE synthetic.dim_institution;
ANALYZE synthetic.dim_user;
ANALYZE synthetic.fact_transactions;


-- =========================================================
-- 6. VERIFY IMPORTED RECORD COUNTS
-- =========================================================

\echo Validating imported record counts...

WITH record_counts AS (

    SELECT
        'market' AS schema_name,
        'market_statistics' AS table_name,
        COUNT(*) AS actual_records,
        45 AS expected_records
    FROM market.market_statistics

    UNION ALL

    SELECT 'market', 'market_channels', COUNT(*), 270
    FROM market.market_channels

    UNION ALL

    SELECT 'market', 'market_weekdays', COUNT(*), 315
    FROM market.market_weekdays

    UNION ALL

    SELECT 'market', 'market_reconciliation', COUNT(*), 45
    FROM market.market_reconciliation

    UNION ALL

    SELECT 'market', 'weekday_reconciliation', COUNT(*), 45
    FROM market.weekday_reconciliation

    UNION ALL

    SELECT 'synthetic', 'dim_channel', COUNT(*), 6
    FROM synthetic.dim_channel

    UNION ALL

    SELECT 'synthetic', 'dim_status', COUNT(*), 5
    FROM synthetic.dim_status

    UNION ALL

    SELECT 'synthetic', 'dim_error_code', COUNT(*), 7
    FROM synthetic.dim_error_code

    UNION ALL

    SELECT 'synthetic', 'dim_date', COUNT(*), 1004
    FROM synthetic.dim_date

    UNION ALL

    SELECT 'synthetic', 'dim_institution', COUNT(*), 10
    FROM synthetic.dim_institution

    UNION ALL

    SELECT 'synthetic', 'dim_user', COUNT(*), 25000
    FROM synthetic.dim_user

    UNION ALL

    SELECT 'synthetic', 'fact_transactions', COUNT(*), 500000
    FROM synthetic.fact_transactions

)

SELECT
    schema_name,
    table_name,
    expected_records,
    actual_records,
    actual_records - expected_records AS difference,

    CASE
        WHEN actual_records = expected_records THEN 'PASS'
        ELSE 'FAIL'
    END AS validation_status

FROM record_counts

ORDER BY
    schema_name,
    table_name;


COMMIT;

\echo Data import completed.

# Mobile Payments Analytics

This project uses Power BI to track how BLIK usage in Poland changed over time and to demonstrate how a payments operations team can monitor transaction volume, failure rates and processing times.

The market analysis uses quarterly BLIK statistics published by NBP. Transaction and operational analysis use a separate set of 500,000 simulated payment attempts.

[Download the Power BI report](https://github.com/AdamChanuza/mobile-payments-analytics/releases/tag/v1.0.0) · [Reproduce the project](docs/reproduce.md)

## Power BI dashboard

### Market Overview

![Market Overview showing BLIK volume, value, channel mix and weekday shares](screenshots/01-market-overview.jpg)

The market page traces quarterly BLIK volume from Q2 2015 to Q2 2026. The capture shows Q2 2026 figures by payment channel and day of the week. Source: nbp.pl, based on data from Polski Standard Płatności and KIR S.A. Snapshot acquired on 6 December 2026. The project reshapes the published data and calculates derived indicators. [Source and reuse terms](docs/data_sources.md)

### Transaction Analytics

![Transaction Analytics showing 2025 Q4 KPIs, a monthly volume trend and a 7 × 24 heatmap](screenshots/02-transaction-analytics.jpg)

The 2025 Q4 selection shows 61,090 synthetic attempts, including 58,921 successful payments. The page also shows the monthly trend across the simulation and breaks down activity by hour, institution and amount.

### Operational Performance

![Operational Performance showing success rates, channel latency, failure reasons and monthly anomalies](screenshots/03-operational-performance.jpg)

This view shows full-period success and failure rates, average and P95 processing time, failure reasons and institution-day anomalies grouped by month.

A hidden **99. KPI Validation** page was used to compare DAX results with PostgreSQL for the full simulation and for 2025 Q4. [KPI definitions and reconciliation](docs/kpi_validation.md).

## Findings

- **BLIK usage.** Quarterly volume rose from 241,315 transactions in Q2 2015 to 822.25 million in Q2 2026, when reported transaction value reached PLN 127.67 billion. The published weekday shares for Q1 2025 total 98.1%. The pipeline retains the source figures, and the report excludes that quarter from its weighted weekday measure. [Market data and attribution](docs/data_sources.md)
- **Synthetic transaction outcomes.** 481,910 of 500,000 attempts succeeded (96.382%), representing PLN 70.13 million in completed payments at an average of PLN 145.52.
- **Synthetic processing times.** Mean processing time was 714.22 ms. P95 was 1,188 ms for the full simulation and 1,196 ms in 2025 Q4. The failure-rate rule flagged 82 institution-days over the full simulation. [Validation results](docs/kpi_validation.md)

## Architecture

```mermaid
flowchart LR
    NBP["NBP BLIK workbook"] --> ETL["Python / pandas: reshape and reconcile"]
    ETL --> Market["CSV → PostgreSQL market tables"]
    Market --> MarketViews["analytics.v_market_*"]
    MarketViews --> MarketBI["Power BI: Market Overview"]

    Seed["Python / NumPy: seeded simulation"] --> Synthetic["CSV → PostgreSQL synthetic star schema"]
    Synthetic --> Tx["analytics.v_transactions and dimensions"]
    Synthetic --> Ops["analytics.v_operational_anomalies"]
    Tx --> TxBI["Power BI: Transaction Analytics"]
    Tx --> OpsBI["Power BI: Operational Performance"]
    Ops --> OpsBI
    Tx --> SQL["SQL KPI reconciliation"]
    Ops --> SQL
    SQL -. compare .-> Validation["Power BI: hidden KPI Validation"]
```

Python reshapes the workbook's quarterly sheet and checks channel totals and weekday shares before exporting CSV files. A separate pipeline generates synthetic records from a fixed seed. PostgreSQL loads the files using client-side `psql \copy` and exposes reporting views in the `analytics` schema.

The synthetic star schema has one fact row per attempt, with date, channel, institution, status, error code and user dimensions. The anomaly fact shares the date and institution dimensions. In Power BI, market tables use a separate quarter dimension. Power Query imports reporting data from PostgreSQL, and DAX calculates counts, rates, amounts, processing-time measures and weighted weekday shares in the current filter context. Anomaly detection runs in PostgreSQL at institution-day grain. [Schema](sql/01_create_schema.sql) · [Analytical views](sql/05_analytical_views.sql).

## Reproduce the project

The setup guide covers downloading the NBP workbook, regenerating the synthetic data, loading PostgreSQL, refreshing the PBIX and running the KPI comparison. [Local setup](docs/reproduce.md) · [KPI query](sql/06_kpi_validation.sql)

## Data provenance

The market tables describe published quarterly BLIK activity. The synthetic tables contain fictional attempts, users, institutions and incidents. [Market source and transformations](docs/data_sources.md) · [Simulation methodology](docs/synthetic_data.md)

**Author** Adam Chanuza

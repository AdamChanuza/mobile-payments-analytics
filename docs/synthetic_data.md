# Synthetic data methodology

The simulation supplies individual payment attempts, outcomes and processing times for the transaction and operational dashboards. The market dashboard uses a separate dataset of NBP aggregates.

## Dataset overview

| Parameter | Value |
|---|---:|
| Transaction attempts | 500,000 |
| Registered users | 25,000 |
| Financial institutions | 10 |
| Payment channels | 6 |
| Transaction statuses | 5 |
| Error codes | 7 |
| Simulation start | 2024-01-01 |
| Simulation end | 2026-09-30 |
| Currency | PLN |
| Random seed | 42 |

## Star schema

| Table | Granularity | Records |
|---|---|---:|
| fact_transactions | Transaction attempt | 500,000 |
| dim_date | Calendar day | 1,004 |
| dim_channel | Payment channel | 6 |
| dim_status | Transaction status | 5 |
| dim_error_code | Error code | 7 |
| dim_institution | Financial institution | 10 |
| dim_user | Registered user | 25,000 |

## Simulation assumptions

The generator models the following patterns:

- Increasing transaction volumes over time.
- Monthly, weekly and hourly seasonality.
- Increased transaction activity during November and December.
- Increasing adoption of contactless payments.
- Different user activity levels across Casual, Regular and Heavy segments.
- Unequal user distribution across financial institutions.
- Channel-specific transaction amount distributions.
- Institution-specific failure probabilities and processing times.
- Increased failure risk during peak hours and for high-value transactions.
- Four simulated operational incidents.

Transaction amounts and processing time variability are generated using log-normal distributions.

All simulation parameters are defined in the Python generation scripts.

## Business rules

- Each attempt belongs to one registered user and uses that user's institution.
- Attempts occur on or after the user's registration date.
- Transaction amounts must be positive.
- Successful transactions must have error code 0.
- Unsuccessful transactions must have an error code consistent with their status.
- Timeout transactions must have a processing time of at least 10,000 milliseconds.
- All foreign keys must reference existing dimension records.

## Simulated incidents

| Institution | Period | Failure multiplier | Latency multiplier |
|---|---|---:|---:|
| Institution 04 | 2024-11-29, 08:00–24:00 | 4.0 | 3.0 |
| Institution 07 | 2025-03-15 – 2025-03-17 | 5.0 | 4.0 |
| Institution 02 | 2025-12-19 – 2025-12-20 | 4.0 | 3.0 |
| Institution 08 | 2026-07-10 – 2026-07-14 | 6.0 | 4.5 |

## Validation and reference values

The generators check row counts, identifier uniqueness, foreign keys, missing values, currency and dates. They also check the amount, processing time, user registration, institution and status-to-error-code rules above. The reference run passed these checks.

The generator reports three additional reference metrics for the full simulation. The Power BI and SQL comparison is documented in [KPI reconciliation](kpi_validation.md).

| KPI | Value |
|---|---:|
| Total attempted value | PLN 73,134,354.30 |
| Median processing time | 551 ms |
| Unique transacting users | 24,453 |

## Reproduction and scope

Both generators use seed 42. The [setup guide](reproduce.md) gives the generation order and PostgreSQL load steps.

All attempts, users, institutions, incidents and processing outcomes in this dataset are fictional. The generator uses the assumptions above. Its operational KPIs describe the simulation only.

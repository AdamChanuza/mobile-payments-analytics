# Public Data Sources

## Source

- Publisher: National Bank of Poland (NBP)
- Original data providers: Polski Standard Płatności and KIR S.A.
- Source URL: https://static.nbp.pl/systemy/platniczy/BLIK.xlsx
- Acquisition date: 2026-12-06
- File format: XLSX
- Frequency: Quarterly
- Coverage: Q2 2015 – Q2 2026
- Number of quarters: 45

## Data Processing

Public data was extracted and transformed using Python and pandas. The original workbook was preserved without modifications.

The quarterly worksheet was transformed from a wide reporting format into three analytical datasets.

| Dataset | Granularity | Records |
|---|---|---:|
| market_statistics | Quarter | 45 |
| market_channels | Quarter and payment channel | 270 |
| market_weekdays | Quarter and weekday | 315 |

## Data Quality

The following validation rules were applied:

- Missing value detection.
- Duplicate record detection.
- Non-negative transaction counts and values.
- Valid quarter numbers.
- Transaction count reconciliation.
- Transaction value reconciliation.
- Weekday share range validation.
- Weekday share reconciliation.

### Validation Results

- All 45 quarters passed transaction count reconciliation.
- All 45 quarters passed transaction value reconciliation within a PLN 1.00 tolerance.
- No duplicate analytical records were detected.
- Historical missing channel values were preserved as nulls.
- 44 out of 45 quarters passed weekday share reconciliation.

### Known Data Quality Issue

For Q1 2025, the sum of weekday transaction shares equals 98.1%, resulting in a deviation of -1.9 percentage points from the expected total.

The original values were preserved. The underlying cause has not been confirmed.

### Validation Tolerances

- Transaction count: exact match.
- Transaction value: PLN 1.00.
- Weekday share: 0.5 percentage points.

These tolerances are project-specific analytical assumptions and do not represent official NBP validation standards.

## Limitations

- Public statistics contain aggregated data rather than individual transactions.
- Q3 2026 is not available in the downloaded workbook.
- Historical channel availability varies.
- Annual statistics are not included in the analytical datasets to avoid double counting.
- Operational metrics will be derived exclusively from clearly identified synthetic data.

This project is independent and is not affiliated with NBP, PSP or BLIK.
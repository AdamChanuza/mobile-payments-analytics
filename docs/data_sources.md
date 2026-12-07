# NBP BLIK market statistics

## Source

- Publisher: National Bank of Poland (NBP)
- Original data providers: Polski Standard Płatności and KIR S.A.
- Source: nbp.pl. [Download the BLIK workbook](https://static.nbp.pl/systemy/platniczy/BLIK.xlsx) · [NBP report referencing the workbook](https://nbp.pl/wp-content/uploads/2025/11/Ocena-I-polrocze_2025.pdf#page=32).
- Acquisition date: 2026-12-06
- File format: XLSX
- Frequency: Quarterly
- Coverage: Q2 2015 – Q2 2026
- Number of quarters: 45
- Quarterly worksheet: `KWARTALNIE ` (the name ends with a space).
- Snapshot SHA-256: `40872f2aafddd899c5ee2cd1e3daa8de3f5e64cf49fc7b5ea570f9a664fa365e`.

## Attribution and reuse

Source: nbp.pl (Narodowy Bank Polski). Original providers for the quarterly series: Polski Standard Płatności and KIR S.A. Snapshot acquired on 6 December 2026. Project processing includes reshaping the source, reconciling totals and computing derived indicators.

Section 2 of the NBP website terms sets default reuse conditions where dataset-specific conditions are absent. It asks for attribution to nbp.pl, origin and acquisition dates or a data update date, disclosure of processing, and creator credit where applicable. Keep this attribution with redistributed figures. The source workbook is retrieved directly from NBP. [NBP website terms, §2](https://static.nbp.pl/dokumenty/regulaminy/regulamin_nbppl.pdf).

## Data processing

The pandas pipeline reads the original workbook and reshapes the quarterly sheet into three analytical datasets.

| Dataset | Granularity | Records |
|---|---|---:|
| market_statistics | Quarter | 45 |
| market_channels | Quarter and payment channel | 270 |
| market_weekdays | Quarter and weekday | 315 |

## Data quality

The pipeline checks keys, missing values, valid quarter numbers, non-negative counts and values, and weekday shares between zero and one. It also checks that channel totals reconcile with the quarterly totals and that all seven weekday shares add up to 100% within the stated tolerance.

- All 45 quarters passed transaction count reconciliation.
- All 45 quarters passed transaction value reconciliation within a PLN 1.00 tolerance.
- No duplicate analytical records were detected.
- Historical missing channel values were preserved as nulls.
- 44 out of 45 quarters passed weekday share reconciliation.

### Q1 2025 weekday shares

The seven shares sum to 98.1%, which is 1.9 percentage points below the expected total. The pipeline retains the published shares and flags the quarter. Power BI excludes the quarter from the weighted weekday share measure. The cause of the gap is unknown.

### Validation tolerances

- Transaction count: exact match.
- Transaction value: PLN 1.00.
- Weekday share: 0.5 percentage points.

These tolerances are project-specific analytical assumptions and do not represent official NBP validation standards.

## Limitations

- Public statistics contain aggregated data rather than individual transactions.
- The reference workbook ends in Q2 2026. NBP may revise the file at the same URL.
- Historical channel availability varies.
- Annual statistics are not included in the analytical datasets to avoid double counting.
- Operational metrics use the separate synthetic dataset.

This project is independent and is not affiliated with NBP, PSP or BLIK.


"""
Mobile Payments Analytics
Public Data Preparation

Author: Adam Chanuza

Purpose:
    Extract, transform and validate quarterly BLIK statistics
    published by the National Bank of Poland (NBP).

Input:
    data/public/BLIK.xlsx

Output:
    data/processed/market_statistics.csv
    data/processed/market_channels.csv
    data/processed/market_weekdays.csv
    data/processed/market_reconciliation.csv
    data/processed/weekday_reconciliation.csv
"""

import pandas as pd
from pathlib import Path


# ============================================================
# 1. CONFIGURATION
# ============================================================

# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[1]
FILE_PATH = PROJECT_ROOT / "data" / "public" / "BLIK.xlsx"
OUTPUT_DIR = PROJECT_ROOT / "data" / "processed"

SHEET_NAME = "KWARTALNIE "

# Project-specific data validation tolerances
VALUE_TOLERANCE = 1.00
SHARE_TOLERANCE = 0.005

# Display settings
pd.set_option("display.float_format", "{:,.2f}".format)

# Payment channel mapping:
# channel name -> (transaction value row, transaction count row)
CHANNELS = {
    "E-commerce": (13, 15),
    "ATM": (20, 22),
    "POS Code": (27, 29),
    "POS Contactless": (34, 36),
    "P2P": (41, 43),
    "Other": (48, 50)
}

# Weekday mapping:
# ISO weekday number -> (source row, weekday name)
WEEKDAYS = {
    1: (55, "Monday"),
    2: (56, "Tuesday"),
    3: (57, "Wednesday"),
    4: (58, "Thursday"),
    5: (59, "Friday"),
    6: (60, "Saturday"),
    7: (61, "Sunday")
}


# ============================================================
# 2. DATA EXTRACTION
# ============================================================

print("\n" + "=" * 60)
print("2. DATA EXTRACTION")
print("=" * 60)

# Load the original NBP workbook without modifying its content.
# The worksheet contains reporting headers and indicators,
# rather than a standard tabular dataset.

df = pd.read_excel(
    FILE_PATH,
    sheet_name=SHEET_NAME,
    header=None
)

print(f"Source file: {FILE_PATH.name}")
print(f"Raw dataset dimensions: {df.shape}")


# ============================================================
# 3. QUARTERLY PERIOD TRANSFORMATION
# ============================================================

# Extract quarterly period labels from the first row.
# The first three columns contain descriptive information.

periods = df.iloc[0, 3:].tolist()

years = []
quarters = []

# Convert labels such as "2024  Q2" into separate
# integer year and quarter values.
# split() handles inconsistent whitespace in source headers.

for period in periods:
    year, quarter = period.split()

    years.append(int(year))
    quarters.append(int(quarter.replace("Q", "")))

print(f"Number of quarterly periods: {len(periods)}")
print(f"First period: {years[0]} Q{quarters[0]}")
print(f"Last period: {years[-1]} Q{quarters[-1]}")


# ============================================================
# 4. MARKET STATISTICS TRANSFORMATION
# ============================================================

print("\n" + "=" * 60)
print("4. MARKET STATISTICS")
print("=" * 60)

# Granularity: one record per quarter.
#
# Extract the fundamental transaction indicators.
# Average values and growth rates will be calculated
# separately using SQL and DAX.

market_statistics = pd.DataFrame({
    "year": years,
    "quarter": quarters,
    "days_in_period": df.iloc[1, 3:].tolist(),
    "transaction_count": df.iloc[8, 3:].tolist(),
    "transaction_value": df.iloc[3, 3:].tolist()
})

print(f"Dataset dimensions: {market_statistics.shape}")

print("\nFirst five records:")
print(market_statistics.head())

print("\nLast five records:")
print(market_statistics.tail())


# ------------------------------------------------------------
# 4.1. Market statistics - data quality validation
# ------------------------------------------------------------

print("\nData types:")
print(market_statistics.dtypes)

print("\nMissing values:")
print(market_statistics.isna().sum())

# Each combination of year and quarter must be unique.

duplicate_periods = market_statistics.duplicated(
    subset=["year", "quarter"]
).sum()

invalid_counts = (
    market_statistics["transaction_count"] < 0
).sum()

invalid_values = (
    market_statistics["transaction_value"] < 0
).sum()

invalid_quarters = (
    ~market_statistics["quarter"].between(1, 4)
).sum()

print(f"\nDuplicate periods: {duplicate_periods}")
print(f"Invalid transaction counts: {invalid_counts}")
print(f"Invalid transaction values: {invalid_values}")
print(f"Invalid quarters: {invalid_quarters}")

print("\nDescriptive statistics:")
print(market_statistics.describe())


# ============================================================
# 5. PAYMENT CHANNEL TRANSFORMATION
# ============================================================

print("\n" + "=" * 60)
print("5. PAYMENT CHANNEL STATISTICS")
print("=" * 60)

# Granularity: one record per quarter and payment channel.
#
# Create a separate DataFrame for each channel using
# the predefined source row mapping.

channel_frames = []

for channel_name, (value_row, count_row) in CHANNELS.items():

    channel_df = pd.DataFrame({
        "year": years,
        "quarter": quarters,
        "channel_name": channel_name,
        "transaction_count": df.iloc[count_row, 3:].tolist(),
        "transaction_value": df.iloc[value_row, 3:].tolist()
    })

    channel_frames.append(channel_df)

# Combine all payment channel datasets into a single table.

market_channels = pd.concat(
    channel_frames,
    ignore_index=True
)

print(f"Dataset dimensions: {market_channels.shape}")

print("\nFirst five records:")
print(market_channels.head())

print("\nRecords by channel:")
print(market_channels["channel_name"].value_counts())


# ------------------------------------------------------------
# 5.1. Payment channel data cleaning
# ------------------------------------------------------------

# Historical missing values are represented by hyphens
# in the original NBP workbook.
#
# Preserve them as null values instead of replacing them
# with zero, as missing data does not necessarily mean
# that no transactions occurred.

print("\nData types before cleaning:")
print(market_channels.dtypes)

market_channels = market_channels.replace(
    r"^\s*-\s*$",
    pd.NA,
    regex=True
)

# Use nullable integers to preserve missing transaction counts.

market_channels["transaction_count"] = pd.to_numeric(
    market_channels["transaction_count"],
    errors="raise"
).astype("Int64")

# Round monetary values to two decimal places.

market_channels["transaction_value"] = pd.to_numeric(
    market_channels["transaction_value"],
    errors="raise"
).round(2)

print("\nData types after cleaning:")
print(market_channels.dtypes)


# ------------------------------------------------------------
# 5.2. Payment channel - data quality validation
# ------------------------------------------------------------

print("\nMissing values by channel:")

print(
    market_channels.groupby("channel_name")[
        ["transaction_count", "transaction_value"]
    ].apply(lambda x: x.isna().sum())
)

# The combination of year, quarter and channel must be unique.

duplicate_channels = market_channels.duplicated(
    subset=["year", "quarter", "channel_name"]
).sum()

invalid_channel_counts = (
    market_channels["transaction_count"] < 0
).sum()

invalid_channel_values = (
    market_channels["transaction_value"] < 0
).sum()

print(f"\nDuplicate records: {duplicate_channels}")
print(f"Invalid transaction counts: {invalid_channel_counts}")
print(f"Invalid transaction values: {invalid_channel_values}")


# ============================================================
# 6. TRANSACTION DATA RECONCILIATION
# ============================================================

print("\n" + "=" * 60)
print("6. TRANSACTION DATA RECONCILIATION")
print("=" * 60)

# Business objective:
# Verify whether aggregated payment channel statistics
# match the official system-wide transaction totals.
#
# Missing historical channel values are excluded from sums.
# min_count=1 prevents an entirely missing group from
# being incorrectly represented as zero.

channel_totals = (
    market_channels
    .groupby(["year", "quarter"])[
        ["transaction_count", "transaction_value"]
    ]
    .sum(min_count=1)
    .reset_index()
)

# Match system-wide totals with aggregated channel totals.
# Validate the expected one-to-one relationship.

reconciliation = market_statistics.merge(
    channel_totals,
    on=["year", "quarter"],
    suffixes=("_total", "_channels"),
    validate="one_to_one"
)

# Calculate differences between both data sources.

reconciliation["count_difference"] = (
    reconciliation["transaction_count_total"]
    - reconciliation["transaction_count_channels"]
)

reconciliation["value_difference"] = (
    reconciliation["transaction_value_total"]
    - reconciliation["transaction_value_channels"]
).round(2)


# ------------------------------------------------------------
# 6.1. Reconciliation validation rules
# ------------------------------------------------------------

# Transaction counts must match exactly.

reconciliation["count_check"] = (
    reconciliation["count_difference"].eq(0)
)

# Monetary differences of up to PLN 1.00 are accepted.
# This is a project-specific analytical tolerance,
# not an official NBP validation standard.

reconciliation["value_check"] = (
    reconciliation["value_difference"].abs()
    <= VALUE_TOLERANCE
)

# Both conditions must be satisfied.

reconciliation["reconciliation_passed"] = (
    reconciliation["count_check"]
    & reconciliation["value_check"]
)

print("\nQuarterly reconciliation results:")

print(
    reconciliation[
        [
            "year",
            "quarter",
            "count_difference",
            "value_difference",
            "reconciliation_passed"
        ]
    ].to_string(index=False)
)

print("\nValidation summary:")
print(
    reconciliation["reconciliation_passed"]
    .value_counts(dropna=False)
)

print("\nMaximum absolute transaction count difference:")
print(reconciliation["count_difference"].abs().max())

print("\nMaximum absolute transaction value difference:")
print(reconciliation["value_difference"].abs().max())


# ============================================================
# 7. WEEKDAY TRANSACTION SHARE TRANSFORMATION
# ============================================================

print("\n" + "=" * 60)
print("7. WEEKDAY TRANSACTION STATISTICS")
print("=" * 60)

# Granularity: one record per quarter and weekday.
#
# Weekday identifiers follow the ISO convention:
# Monday = 1, Sunday = 7.

weekday_frames = []

for weekday_id, (row, weekday_name) in WEEKDAYS.items():

    weekday_df = pd.DataFrame({
        "year": years,
        "quarter": quarters,
        "weekday_id": weekday_id,
        "weekday_name": weekday_name,
        "transaction_share": df.iloc[row, 3:].tolist()
    })

    weekday_frames.append(weekday_df)

market_weekdays = pd.concat(
    weekday_frames,
    ignore_index=True
)

# Convert source percentages from the 0-100 scale
# to decimal proportions on the 0-1 scale.
#
# Example: 14.6% -> 0.146

market_weekdays["transaction_share"] = (
    pd.to_numeric(
        market_weekdays["transaction_share"],
        errors="raise"
    ) / 100
)

print(f"Dataset dimensions: {market_weekdays.shape}")

print("\nFirst five records:")

print(
    market_weekdays.head().to_string(
        index=False,
        float_format=lambda x: f"{x:.8f}"
    )
)


# ------------------------------------------------------------
# 7.1. Weekday statistics - data quality validation
# ------------------------------------------------------------

print("\nMissing values:")
print(market_weekdays.isna().sum())

duplicate_weekdays = market_weekdays.duplicated(
    subset=["year", "quarter", "weekday_id"]
).sum()

invalid_weekday_shares = (
    ~market_weekdays["transaction_share"].between(0, 1)
).sum()

print(f"\nDuplicate weekday records: {duplicate_weekdays}")
print(f"Invalid weekday shares: {invalid_weekday_shares}")


# ============================================================
# 8. WEEKDAY SHARE RECONCILIATION
# ============================================================

print("\n" + "=" * 60)
print("8. WEEKDAY SHARE RECONCILIATION")
print("=" * 60)

# Business objective:
# Verify whether the combined shares of all seven weekdays
# equal approximately 100% within each quarter.
#
# min_count=7 requires all seven weekday values to be
# available before calculating the quarterly total.

weekday_totals = (
    market_weekdays
    .groupby(["year", "quarter"])["transaction_share"]
    .sum(min_count=7)
    .reset_index()
)

weekday_totals["difference"] = (
    weekday_totals["transaction_share"] - 1
)

# Accept deviations of up to 0.5 percentage points.
# This tolerance accounts for potential source rounding.

weekday_totals["validation_passed"] = (
    weekday_totals["difference"].abs()
    <= SHARE_TOLERANCE
)

print("\nQuarterly weekday reconciliation:")

print(
    weekday_totals.to_string(
        index=False,
        float_format=lambda x: f"{x:.8f}"
    )
)

print("\nValidation summary:")
print(
    weekday_totals["validation_passed"]
    .value_counts(dropna=False)
)


# ------------------------------------------------------------
# 8.1. Identification of data quality exceptions
# ------------------------------------------------------------

# Preserve source values without correction.
# Periods exceeding the tolerance are flagged for investigation.

weekday_exceptions = weekday_totals[
    ~weekday_totals["validation_passed"]
]

print("\nPeriods requiring investigation:")

print(
    weekday_exceptions.to_string(
        index=False,
        float_format=lambda x: f"{x:.8f}"
    )
)

# Display individual weekday shares for all flagged periods.

if not weekday_exceptions.empty:

    exception_details = market_weekdays.merge(
        weekday_exceptions[["year", "quarter"]],
        on=["year", "quarter"],
        how="inner"
    )

    print("\nDetailed weekday shares for flagged periods:")

    print(
        exception_details.to_string(
            index=False,
            float_format=lambda x: f"{x:.8f}"
        )
    )


# ============================================================
# 9. DATA EXPORT
# ============================================================

print("\n" + "=" * 60)
print("9. DATA EXPORT")
print("=" * 60)

# Create the output directory if it does not exist.

OUTPUT_DIR.mkdir(
    parents=True,
    exist_ok=True
)

# Prepare monetary values for export.
# PostgreSQL will store monetary amounts using NUMERIC(18,2).

market_statistics["transaction_value"] = (
    market_statistics["transaction_value"].round(2)
)

# Export analytical datasets.

market_statistics.to_csv(
    OUTPUT_DIR / "market_statistics.csv",
    index=False
)

market_channels.to_csv(
    OUTPUT_DIR / "market_channels.csv",
    index=False
)

market_weekdays.to_csv(
    OUTPUT_DIR / "market_weekdays.csv",
    index=False
)

# Export reconciliation and validation results.

reconciliation.to_csv(
    OUTPUT_DIR / "market_reconciliation.csv",
    index=False
)

weekday_totals.to_csv(
    OUTPUT_DIR / "weekday_reconciliation.csv",
    index=False
)


# ============================================================
# 10. PROCESSING SUMMARY
# ============================================================

print("\n" + "=" * 60)
print("10. PROCESSING SUMMARY")
print("=" * 60)

print(
    f"Market statistics records: {len(market_statistics)}"
)

print(
    f"Market channel records: {len(market_channels)}"
)

print(
    f"Market weekday records: {len(market_weekdays)}"
)

total_records = (
    len(market_statistics)
    + len(market_channels)
    + len(market_weekdays)
)

print(f"Total analytical records: {total_records}")

print(
    "Transaction reconciliation passed: "
    f"{reconciliation['reconciliation_passed'].sum()}"
    f"/{len(reconciliation)}"
)

print(
    "Weekday reconciliation passed: "
    f"{weekday_totals['validation_passed'].sum()}"
    f"/{len(weekday_totals)}"
)

print(f"Weekday quality exceptions: {len(weekday_exceptions)}")

print(f"\nOutput directory: {OUTPUT_DIR}")
print("All public datasets exported successfully.")
print("=" * 60)

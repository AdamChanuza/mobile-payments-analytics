"""
Mobile Payments Analytics
Synthetic Dimension Generation

Author: Adam Chanuza

Purpose:
    Generate dimension tables for the synthetic
    transaction data model.
"""

import pandas as pd
import numpy as np
from pathlib import Path


# ============================================================
# 1. CONFIGURATION
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[1]
OUTPUT_DIR = PROJECT_ROOT / "data" / "synthetic"

RANDOM_SEED = 42

START_DATE = "2024-01-01"
END_DATE = "2026-09-30"

N_USERS = 25_000
N_INSTITUTIONS = 10

rng = np.random.default_rng(RANDOM_SEED)

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# ============================================================
# 2. PAYMENT CHANNEL DIMENSION
# ============================================================

# Payment channel classification based on public NBP statistics.

dim_channel = pd.DataFrame({
    "channel_id": [1, 2, 3, 4, 5, 6],
    "channel_name": [
        "E-commerce",
        "ATM",
        "POS Code",
        "POS Contactless",
        "P2P",
        "Other"
    ],
    "channel_group": [
        "Online",
        "Cash",
        "In-store",
        "In-store",
        "Transfer",
        "Other"
    ]
})

print("\nPayment channel dimension:")
print(dim_channel)


# ============================================================
# 3. TRANSACTION STATUS DIMENSION
# ============================================================

# Define possible outcomes of a transaction attempt.

dim_status = pd.DataFrame({
    "status_id": [1, 2, 3, 4, 5],
    "status_name": [
        "SUCCESS",
        "DECLINED",
        "FAILED",
        "TIMEOUT",
        "CANCELLED"
    ],
    "is_successful": [
        True,
        False,
        False,
        False,
        False
    ]
})

print("\nTransaction status dimension:")
print(dim_status)


# ============================================================
# 4. ERROR CODE DIMENSION
# ============================================================

# Define synthetic transaction failure reasons.
# Error code 0 represents a successful transaction.

dim_error_code = pd.DataFrame({
    "error_code_id": [0, 1, 2, 3, 4, 5, 6],
    "error_name": [
        "No error",
        "Invalid code",
        "Insufficient funds",
        "Authorization declined",
        "Processing timeout",
        "Technical error",
        "User cancellation"
    ]
})

print("\nError code dimension:")
print(dim_error_code)


# ============================================================
# 5. DATE DIMENSION
# ============================================================

# Generate a continuous daily calendar for the simulation period.

dates = pd.date_range(
    start=START_DATE,
    end=END_DATE,
    freq="D"
)

dim_date = pd.DataFrame({
    "date": dates
})

# Generate a numeric date key in YYYYMMDD format.

dim_date["date_id"] = (
    dim_date["date"].dt.strftime("%Y%m%d").astype(int)
)

# Extract calendar attributes.

dim_date["year"] = dim_date["date"].dt.year
dim_date["quarter"] = dim_date["date"].dt.quarter
dim_date["month"] = dim_date["date"].dt.month
dim_date["month_name"] = dim_date["date"].dt.month_name()
dim_date["day"] = dim_date["date"].dt.day

# Extract ISO week and weekday attributes.

dim_date["iso_year"] = (
    dim_date["date"].dt.isocalendar().year.astype(int)
)

dim_date["week_number"] = (
    dim_date["date"].dt.isocalendar().week.astype(int)
)

dim_date["weekday_id"] = dim_date["date"].dt.dayofweek + 1
dim_date["weekday_name"] = dim_date["date"].dt.day_name()

# Identify weekends.

dim_date["is_weekend"] = dim_date["weekday_id"].isin([6, 7])

# Create period labels for reporting.

dim_date["year_month"] = dim_date["date"].dt.strftime("%Y-%m")

dim_date["year_quarter"] = (
    dim_date["year"].astype(str)
    + " Q"
    + dim_date["quarter"].astype(str)
)


# Arrange columns in a logical order.

dim_date = dim_date[[
    "date_id",
    "date",
    "year",
    "quarter",
    "month",
    "month_name",
    "day",
    "iso_year",
    "week_number",
    "weekday_id",
    "weekday_name",
    "is_weekend",
    "year_month",
    "year_quarter"
]]


# ------------------------------------------------------------
# 5.1. Date dimension - data quality validation
# ------------------------------------------------------------

print("\nDate dimension:")
print(dim_date.head().to_string(index=False))

print("\nLast five records:")
print(dim_date.tail().to_string(index=False))

print(f"\nDataset dimensions: {dim_date.shape}")

print("\nMissing values:")
print(dim_date.isna().sum())

print("\nDuplicate date identifiers:")
print(dim_date["date_id"].duplicated().sum())

print("\nWeekend distribution:")
print(dim_date["is_weekend"].value_counts())

print("\nRecords by year:")
print(dim_date["year"].value_counts().sort_index())


# ============================================================
# 6. FINANCIAL INSTITUTION DIMENSION
# ============================================================

# Generate fictional financial institutions.
# Institution names and classifications are synthetic.

dim_institution = pd.DataFrame({
    "institution_id": np.arange(1, N_INSTITUTIONS + 1),

    "institution_name": [
        f"Institution {i:02d}"
        for i in range(1, N_INSTITUTIONS + 1)
    ],

    "institution_type": [
        "Commercial Bank",
        "Commercial Bank",
        "Commercial Bank",
        "Commercial Bank",
        "Commercial Bank",
        "Commercial Bank",
        "Cooperative Bank",
        "Cooperative Bank",
        "Fintech",
        "Fintech"
    ],

    "institution_segment": [
        "Large",
        "Large",
        "Large",
        "Medium",
        "Medium",
        "Medium",
        "Small",
        "Small",
        "Medium",
        "Small"
    ]
})

print("\nFinancial institution dimension:")
print(dim_institution.to_string(index=False))


# ------------------------------------------------------------
# 6.1. Institution dimension - data quality validation
# ------------------------------------------------------------

print(f"\nDataset dimensions: {dim_institution.shape}")

print("\nMissing values:")
print(dim_institution.isna().sum())

print("\nDuplicate institution identifiers:")
print(dim_institution["institution_id"].duplicated().sum())

print("\nInstitutions by type:")
print(dim_institution["institution_type"].value_counts())

print("\nInstitutions by segment:")
print(dim_institution["institution_segment"].value_counts())


# ============================================================
# 7. USER DIMENSION
# ============================================================

# Define the probability of user assignment to each
# fictional financial institution.

institution_probabilities = [
    0.22, 0.18, 0.16,
    0.10, 0.09, 0.08,
    0.03, 0.03, 0.07, 0.04
]

user_institutions = rng.choice(
    dim_institution["institution_id"].to_numpy(),
    size=N_USERS,
    p=institution_probabilities
)

# Generate synthetic age groups.

age_groups = [
    "18-24",
    "25-34",
    "35-44",
    "45-54",
    "55+"
]

age_probabilities = [
    0.15,
    0.30,
    0.25,
    0.18,
    0.12
]

user_age_groups = rng.choice(
    age_groups,
    size=N_USERS,
    p=age_probabilities
)

# Assign users to activity-based segments.

user_segments = rng.choice(
    ["Casual", "Regular", "Heavy"],
    size=N_USERS,
    p=[0.50, 0.35, 0.15]
)


# Generate user registration dates.
# Some users joined before the transaction simulation period.

registration_dates = pd.date_range(
    start="2018-01-01",
    end=END_DATE,
    freq="D"
)

user_registration_dates = rng.choice(
    registration_dates.to_numpy(),
    size=N_USERS
)


# Combine generated attributes into the user dimension.

dim_user = pd.DataFrame({
    "user_id": np.arange(1, N_USERS + 1),
    "institution_id": user_institutions,
    "registration_date": user_registration_dates,
    "age_group": user_age_groups,
    "user_segment": user_segments
})

print("\nUser dimension:")
print(dim_user.head(10).to_string(index=False))


# ------------------------------------------------------------
# 7.1. User dimension - data quality validation
# ------------------------------------------------------------

print(f"\nDataset dimensions: {dim_user.shape}")

print("\nMissing values:")
print(dim_user.isna().sum())

print("\nDuplicate user identifiers:")
print(dim_user["user_id"].duplicated().sum())

print("\nInvalid institution references:")
print(
    (~dim_user["institution_id"].isin(
        dim_institution["institution_id"]
    )).sum()
)

print("\nRegistration date range:")
print(dim_user["registration_date"].min())
print(dim_user["registration_date"].max())

print("\nUsers by institution:")
print(
    dim_user["institution_id"]
    .value_counts()
    .sort_index()
)

print("\nAge group distribution (%):")
print(
    dim_user["age_group"]
    .value_counts(normalize=True)
    .mul(100)
    .round(2)
)

print("\nUser segment distribution (%):")
print(
    dim_user["user_segment"]
    .value_counts(normalize=True)
    .mul(100)
    .round(2)
)

# ============================================================
# 8. DIMENSION DATA QUALITY VALIDATION
# ============================================================

# Define all dimension tables and their primary keys.

dimensions = {
    "dim_channel": (dim_channel, "channel_id"),
    "dim_status": (dim_status, "status_id"),
    "dim_error_code": (dim_error_code, "error_code_id"),
    "dim_date": (dim_date, "date_id"),
    "dim_institution": (dim_institution, "institution_id"),
    "dim_user": (dim_user, "user_id")
}

# Validate primary key uniqueness and data completeness.

for table_name, (table, primary_key) in dimensions.items():

    assert table[primary_key].is_unique, (
        f"{table_name}: Duplicate primary keys detected"
    )

    assert not table.isna().any().any(), (
        f"{table_name}: Missing values detected"
    )

    print(f"{table_name}: Validation passed")


# Validate foreign key relationships.

assert dim_user["institution_id"].isin(
    dim_institution["institution_id"]
).all(), "Invalid institution references"

# Validate expected user count.

assert len(dim_user) == N_USERS, (
    "Unexpected number of users"
)

print("\nAll dimension validation checks passed.")

# ============================================================
# 9. DIMENSION DATA EXPORT
# ============================================================

for table_name, (table, primary_key) in dimensions.items():

    file_path = OUTPUT_DIR / f"{table_name}.csv"

    table.to_csv(file_path, index=False)

    print(
        f"Exported {table_name}: "
        f"{len(table):,} records"
    )


    # ============================================================
# 10. PROCESSING SUMMARY
# ============================================================

print("\n" + "=" * 60)
print("DIMENSION GENERATION SUMMARY")
print("=" * 60)

total_records = 0

for table_name, (table, primary_key) in dimensions.items():

    print(f"{table_name}: {len(table):,} records")

    total_records += len(table)

print(f"\nTotal dimension tables: {len(dimensions)}")
print(f"Total dimension records: {total_records:,}")
print(f"Random seed: {RANDOM_SEED}")
print(f"Output directory: {OUTPUT_DIR}")

print("\nAll dimension datasets exported successfully.")
print("=" * 60)

"""
Mobile Payments Analytics
Synthetic Transaction Generation

Author: Adam Chanuza

Purpose:
    Generate 500,000 reproducible synthetic transaction attempts
    for business intelligence and operational analytics.

Input:
    data/synthetic/dim_channel.csv
    data/synthetic/dim_status.csv
    data/synthetic/dim_error_code.csv
    data/synthetic/dim_date.csv
    data/synthetic/dim_institution.csv
    data/synthetic/dim_user.csv

Output:
    data/synthetic/fact_transactions.csv

Disclaimer:
    All generated transactions, operational metrics, probabilities
    and simulated incidents are fictional. They do not represent
    actual BLIK transaction-level data or internal system metrics.
"""

from pathlib import Path

import numpy as np
import pandas as pd


# ============================================================
# 1. CONFIGURATION
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data" / "synthetic"

N_TRANSACTIONS = 500_000
RANDOM_SEED = 42

START_DATE = "2024-01-01"
END_DATE = "2026-09-30"

CURRENCY = "PLN"

rng = np.random.default_rng(RANDOM_SEED)

pd.set_option("display.float_format", "{:,.2f}".format)


# ============================================================
# 2. SIMULATION PARAMETERS
# ============================================================

# Monthly seasonality factors.
# November and December represent increased shopping activity.

MONTHLY_WEIGHTS = {
    1: 0.90,
    2: 0.88,
    3: 1.00,
    4: 1.02,
    5: 1.03,
    6: 1.05,
    7: 1.00,
    8: 1.00,
    9: 1.08,
    10: 1.10,
    11: 1.25,
    12: 1.45
}

# Weekly transaction activity.
# Monday = 1, Sunday = 7.

WEEKDAY_WEIGHTS = {
    1: 1.02,
    2: 1.00,
    3: 1.02,
    4: 1.05,
    5: 1.15,
    6: 0.95,
    7: 0.75
}

# Relative transaction activity by hour of day.

HOURLY_WEIGHTS = np.array([
    0.20, 0.12, 0.08, 0.06,
    0.06, 0.10, 0.25, 0.45,
    0.65, 0.80, 0.90, 1.00,
    1.10, 1.05, 1.00, 1.05,
    1.15, 1.30, 1.40, 1.35,
    1.15, 0.90, 0.65, 0.40
])

# Relative activity by synthetic user segment.

USER_ACTIVITY_WEIGHTS = {
    "Casual": 1.0,
    "Regular": 3.0,
    "Heavy": 8.0
}

# Channel probabilities by year.
# Simulate increasing adoption of contactless payments.

CHANNEL_PROBABILITIES = {
    2024: [0.48, 0.025, 0.19, 0.12, 0.175, 0.01],
    2025: [0.46, 0.020, 0.16, 0.17, 0.180, 0.01],
    2026: [0.44, 0.015, 0.13, 0.22, 0.185, 0.01]
}

# Transaction amount parameters.
# channel_id -> (median, sigma, minimum, maximum)
#
# Log-normal distributions simulate right-skewed amounts:
# many relatively small payments and fewer large payments.

AMOUNT_PARAMETERS = {
    1: (120, 0.95, 1, 10_000),
    2: (300, 0.65, 20, 4_000),
    3: (65, 0.85, 1, 5_000),
    4: (45, 0.80, 1, 3_000),
    5: (80, 1.05, 1, 5_000),
    6: (100, 0.90, 1, 5_000)
}

# Base probability of an unsuccessful transaction by channel.

CHANNEL_FAILURE_PROBABILITIES = {
    1: 0.045,
    2: 0.035,
    3: 0.030,
    4: 0.022,
    5: 0.025,
    6: 0.040
}

# Synthetic institution-specific failure rate multipliers.

INSTITUTION_FAILURE_MULTIPLIERS = {
    1: 0.85,
    2: 0.90,
    3: 0.95,
    4: 1.00,
    5: 1.10,
    6: 1.15,
    7: 1.30,
    8: 1.40,
    9: 0.90,
    10: 1.20
}

# Base processing time in milliseconds by channel.

CHANNEL_LATENCY = {
    1: 650,
    2: 900,
    3: 550,
    4: 350,
    5: 450,
    6: 700
}

# Synthetic institution-specific latency multipliers.

INSTITUTION_LATENCY_MULTIPLIERS = {
    1: 0.85,
    2: 0.90,
    3: 0.95,
    4: 1.00,
    5: 1.10,
    6: 1.20,
    7: 1.35,
    8: 1.50,
    9: 0.80,
    10: 1.15
}

# Fictional operational incidents.
# Each incident affects a selected institution and period.

INCIDENTS = [
    {
        "institution_id": 4,
        "start": "2024-11-29 08:00:00",
        "end": "2024-11-30 00:00:00",
        "failure_multiplier": 4.0,
        "latency_multiplier": 3.0
    },
    {
        "institution_id": 7,
        "start": "2025-03-15 00:00:00",
        "end": "2025-03-18 00:00:00",
        "failure_multiplier": 5.0,
        "latency_multiplier": 4.0
    },
    {
        "institution_id": 2,
        "start": "2025-12-19 00:00:00",
        "end": "2025-12-21 00:00:00",
        "failure_multiplier": 4.0,
        "latency_multiplier": 3.0
    },
    {
        "institution_id": 8,
        "start": "2026-07-10 00:00:00",
        "end": "2026-07-15 00:00:00",
        "failure_multiplier": 6.0,
        "latency_multiplier": 4.5
    }
]


# ============================================================
# 3. LOAD DIMENSION TABLES
# ============================================================

print("\n" + "=" * 60)
print("3. LOAD DIMENSION TABLES")
print("=" * 60)

dim_channel = pd.read_csv(
    DATA_DIR / "dim_channel.csv"
)

dim_status = pd.read_csv(
    DATA_DIR / "dim_status.csv"
)

dim_error_code = pd.read_csv(
    DATA_DIR / "dim_error_code.csv"
)

dim_date = pd.read_csv(
    DATA_DIR / "dim_date.csv",
    parse_dates=["date"]
)

dim_institution = pd.read_csv(
    DATA_DIR / "dim_institution.csv"
)

dim_user = pd.read_csv(
    DATA_DIR / "dim_user.csv",
    parse_dates=["registration_date"]
)

print(f"Channels: {len(dim_channel):,}")
print(f"Statuses: {len(dim_status):,}")
print(f"Error codes: {len(dim_error_code):,}")
print(f"Calendar days: {len(dim_date):,}")
print(f"Institutions: {len(dim_institution):,}")
print(f"Users: {len(dim_user):,}")

print("\nDimension tables loaded successfully.")


# ============================================================
# 4. INITIALIZE TRANSACTION FACT TABLE
# ============================================================

print("\n" + "=" * 60)
print("4. INITIALIZE TRANSACTION FACT TABLE")
print("=" * 60)

fact_transactions = pd.DataFrame({
    "transaction_id": np.arange(
        1,
        N_TRANSACTIONS + 1,
        dtype=np.int64
    )
})

print(f"Initialized {N_TRANSACTIONS:,} transaction records.")


# ============================================================
# 5. GENERATE TRANSACTION DATES
# ============================================================

print("\n" + "=" * 60)
print("5. GENERATE TRANSACTION DATES")
print("=" * 60)

calendar = dim_date[
    dim_date["date"].between(
        pd.Timestamp(START_DATE),
        pd.Timestamp(END_DATE)
    )
].copy()

calendar = calendar.sort_values("date").reset_index(drop=True)

# Simulate long-term growth in transaction volume.
# Relative daily demand increases from 1.0 to 1.8.

growth_weights = np.linspace(
    1.0,
    1.8,
    len(calendar)
)

monthly_weights = (
    calendar["month"]
    .map(MONTHLY_WEIGHTS)
    .to_numpy()
)

weekday_weights = (
    calendar["weekday_id"]
    .map(WEEKDAY_WEIGHTS)
    .to_numpy()
)

# Combine growth and seasonality into daily probabilities.

daily_weights = (
    growth_weights
    * monthly_weights
    * weekday_weights
)

daily_probabilities = (
    daily_weights / daily_weights.sum()
)

transaction_dates = rng.choice(
    calendar["date"].to_numpy(),
    size=N_TRANSACTIONS,
    p=daily_probabilities
)

transaction_dates = pd.to_datetime(transaction_dates)

print("Transaction dates generated successfully.")


# ============================================================
# 6. GENERATE TRANSACTION TIMESTAMPS
# ============================================================

print("\n" + "=" * 60)
print("6. GENERATE TRANSACTION TIMESTAMPS")
print("=" * 60)

hourly_probabilities = (
    HOURLY_WEIGHTS / HOURLY_WEIGHTS.sum()
)

transaction_hours = rng.choice(
    np.arange(24),
    size=N_TRANSACTIONS,
    p=hourly_probabilities
)

transaction_minutes = rng.integers(
    0, 60,
    size=N_TRANSACTIONS
)

transaction_seconds = rng.integers(
    0, 60,
    size=N_TRANSACTIONS
)

fact_transactions["transaction_timestamp"] = (
    transaction_dates
    + pd.to_timedelta(transaction_hours, unit="h")
    + pd.to_timedelta(transaction_minutes, unit="m")
    + pd.to_timedelta(transaction_seconds, unit="s")
)

fact_transactions["date_id"] = (
    fact_transactions["transaction_timestamp"]
    .dt.strftime("%Y%m%d")
    .astype(int)
)

print("Transaction timestamps generated successfully.")


# ============================================================
# 7. ASSIGN USERS AND FINANCIAL INSTITUTIONS
# ============================================================

print("\n" + "=" * 60)
print("7. ASSIGN USERS AND FINANCIAL INSTITUTIONS")
print("=" * 60)

# A user can only perform a transaction on or after
# their registration date.

users = dim_user.sort_values(
    "registration_date"
).reset_index(drop=True)

registration_dates = users[
    "registration_date"
].to_numpy(dtype="datetime64[ns]")

user_activity_weights = (
    users["user_segment"]
    .map(USER_ACTIVITY_WEIGHTS)
    .to_numpy(dtype=float)
)

user_ids = users["user_id"].to_numpy()

assigned_user_ids = np.empty(
    N_TRANSACTIONS,
    dtype=np.int64
)

# Group transaction positions by date to efficiently
# sample eligible users for each individual day.

transaction_date_series = (
    fact_transactions["transaction_timestamp"]
    .dt.normalize()
)

transactions_by_date = (
    transaction_date_series
    .groupby(transaction_date_series)
    .indices
)

for transaction_date, positions in transactions_by_date.items():

    # Determine the number of users already registered
    # on the selected transaction date.

    eligible_count = np.searchsorted(
        registration_dates,
        np.datetime64(transaction_date),
        side="right"
    )

    eligible_user_ids = user_ids[:eligible_count]

    eligible_weights = user_activity_weights[:eligible_count]

    eligible_probabilities = (
        eligible_weights / eligible_weights.sum()
    )

    assigned_user_ids[positions] = rng.choice(
        eligible_user_ids,
        size=len(positions),
        p=eligible_probabilities
    )

fact_transactions["user_id"] = assigned_user_ids

# Each transaction inherits its financial institution
# from the selected user's assigned institution.

user_institution_map = (
    dim_user
    .set_index("user_id")["institution_id"]
)

fact_transactions["institution_id"] = (
    fact_transactions["user_id"]
    .map(user_institution_map)
    .astype(int)
)

print("Users assigned successfully.")
print("Financial institutions assigned successfully.")


# ============================================================
# 8. ASSIGN PAYMENT CHANNELS
# ============================================================

print("\n" + "=" * 60)
print("8. ASSIGN PAYMENT CHANNELS")
print("=" * 60)

channel_ids = (
    dim_channel["channel_id"]
    .sort_values()
    .to_numpy()
)

transaction_years = (
    fact_transactions["transaction_timestamp"]
    .dt.year
    .to_numpy()
)

assigned_channels = np.empty(
    N_TRANSACTIONS,
    dtype=np.int16
)

# Assign payment channels using year-specific probabilities.

for year, probabilities in CHANNEL_PROBABILITIES.items():

    year_mask = transaction_years == year

    assigned_channels[year_mask] = rng.choice(
        channel_ids,
        size=year_mask.sum(),
        p=probabilities
    )

fact_transactions["channel_id"] = assigned_channels

print("Payment channels assigned successfully.")


# ============================================================
# 9. GENERATE TRANSACTION AMOUNTS
# ============================================================

print("\n" + "=" * 60)
print("9. GENERATE TRANSACTION AMOUNTS")
print("=" * 60)

transaction_amounts = np.zeros(
    N_TRANSACTIONS,
    dtype=float
)

for channel_id, parameters in AMOUNT_PARAMETERS.items():

    median, sigma, minimum, maximum = parameters

    channel_mask = (
        fact_transactions["channel_id"]
        .to_numpy() == channel_id
    )

    generated_amounts = rng.lognormal(
        mean=np.log(median),
        sigma=sigma,
        size=channel_mask.sum()
    )

    generated_amounts = np.clip(
        generated_amounts,
        minimum,
        maximum
    )

    # ATM withdrawals are simulated in multiples of PLN 20.

    if channel_id == 2:

        generated_amounts = (
            np.round(generated_amounts / 20) * 20
        )

        generated_amounts = np.clip(
            generated_amounts,
            minimum,
            maximum
        )

    transaction_amounts[channel_mask] = generated_amounts

fact_transactions["amount"] = np.round(
    transaction_amounts,
    2
)

fact_transactions["currency"] = CURRENCY

print("Transaction amounts generated successfully.")


# ============================================================
# 10. GENERATE TRANSACTION FAILURE PROBABILITIES
# ============================================================

print("\n" + "=" * 60)
print("10. GENERATE FAILURE PROBABILITIES")
print("=" * 60)

channel_failure_rates = (
    fact_transactions["channel_id"]
    .map(CHANNEL_FAILURE_PROBABILITIES)
    .to_numpy(dtype=float)
)

institution_failure_multipliers = (
    fact_transactions["institution_id"]
    .map(INSTITUTION_FAILURE_MULTIPLIERS)
    .to_numpy(dtype=float)
)

failure_probabilities = (
    channel_failure_rates
    * institution_failure_multipliers
)

# Higher-value transactions have a moderately increased
# probability of unsuccessful authorization.

high_value_mask = (
    fact_transactions["amount"].to_numpy() > 1_000
)

failure_probabilities[high_value_mask] *= 1.30

# Peak-hour traffic introduces a small additional failure risk.

peak_hour_mask = (
    fact_transactions["transaction_timestamp"]
    .dt.hour
    .between(17, 20)
    .to_numpy()
)

failure_probabilities[peak_hour_mask] *= 1.15

# Initialize incident tracking arrays.

incident_mask = np.zeros(
    N_TRANSACTIONS,
    dtype=bool
)

incident_latency_multiplier = np.ones(
    N_TRANSACTIONS,
    dtype=float
)


# ============================================================
# 11. SIMULATE OPERATIONAL INCIDENTS
# ============================================================

print("\n" + "=" * 60)
print("11. SIMULATE OPERATIONAL INCIDENTS")
print("=" * 60)

for incident in INCIDENTS:

    current_incident_mask = (
        (
            fact_transactions["institution_id"]
            == incident["institution_id"]
        )
        & (
            fact_transactions["transaction_timestamp"]
            >= pd.Timestamp(incident["start"])
        )
        & (
            fact_transactions["transaction_timestamp"]
            < pd.Timestamp(incident["end"])
        )
    ).to_numpy()

    failure_probabilities[current_incident_mask] *= (
        incident["failure_multiplier"]
    )

    incident_latency_multiplier[current_incident_mask] *= (
        incident["latency_multiplier"]
    )

    incident_mask |= current_incident_mask

    print(
        f"Institution {incident['institution_id']:02d} | "
        f"{incident['start']} - {incident['end']} | "
        f"Affected transactions: {current_incident_mask.sum():,}"
    )

# Ensure that failure probabilities remain within
# the valid probability range.

failure_probabilities = np.clip(
    failure_probabilities,
    0.001,
    0.80
)


# ============================================================
# 12. GENERATE TRANSACTION STATUSES
# ============================================================

print("\n" + "=" * 60)
print("12. GENERATE TRANSACTION STATUSES")
print("=" * 60)

# All transactions initially receive SUCCESS status.

transaction_statuses = np.ones(
    N_TRANSACTIONS,
    dtype=np.int16
)

unsuccessful_mask = (
    rng.random(N_TRANSACTIONS)
    < failure_probabilities
)

# Standard unsuccessful transaction distribution:
# DECLINED, FAILED, TIMEOUT, CANCELLED.

normal_failure_mask = (
    unsuccessful_mask & ~incident_mask
)

transaction_statuses[normal_failure_mask] = rng.choice(
    [2, 3, 4, 5],
    size=normal_failure_mask.sum(),
    p=[0.55, 0.20, 0.15, 0.10]
)

# During incidents, technical failures and timeouts
# account for a larger proportion of unsuccessful attempts.

incident_failure_mask = (
    unsuccessful_mask & incident_mask
)

transaction_statuses[incident_failure_mask] = rng.choice(
    [2, 3, 4, 5],
    size=incident_failure_mask.sum(),
    p=[0.15, 0.40, 0.40, 0.05]
)

fact_transactions["status_id"] = transaction_statuses

print("Transaction statuses generated successfully.")


# ============================================================
# 13. ASSIGN ERROR CODES
# ============================================================

print("\n" + "=" * 60)
print("13. ASSIGN ERROR CODES")
print("=" * 60)

# Error code 0 represents a successful transaction.

error_codes = np.zeros(
    N_TRANSACTIONS,
    dtype=np.int16
)

# DECLINED:
# Invalid code, insufficient funds or authorization declined.

declined_mask = transaction_statuses == 2

error_codes[declined_mask] = rng.choice(
    [1, 2, 3],
    size=declined_mask.sum(),
    p=[0.25, 0.50, 0.25]
)

# FAILED: technical error.
error_codes[transaction_statuses == 3] = 5

# TIMEOUT: processing timeout.
error_codes[transaction_statuses == 4] = 4

# CANCELLED: user cancellation.
error_codes[transaction_statuses == 5] = 6

fact_transactions["error_code_id"] = error_codes

print("Error codes assigned successfully.")


# ============================================================
# 14. GENERATE PROCESSING TIMES
# ============================================================

print("\n" + "=" * 60)
print("14. GENERATE PROCESSING TIMES")
print("=" * 60)

base_latency = (
    fact_transactions["channel_id"]
    .map(CHANNEL_LATENCY)
    .to_numpy(dtype=float)
)

institution_latency = (
    fact_transactions["institution_id"]
    .map(INSTITUTION_LATENCY_MULTIPLIERS)
    .to_numpy(dtype=float)
)

# Introduce right-skewed variability in processing times.

latency_noise = rng.lognormal(
    mean=0,
    sigma=0.35,
    size=N_TRANSACTIONS
)

processing_times = (
    base_latency
    * institution_latency
    * latency_noise
    * incident_latency_multiplier
)

# Increased traffic during peak hours.

processing_times[peak_hour_mask] *= 1.15

# Technical failures may require additional processing.

processing_times[transaction_statuses == 3] *= 1.80

# Timeout transactions exceed the synthetic timeout threshold.

timeout_mask = transaction_statuses == 4

processing_times[timeout_mask] = rng.integers(
    10_000,
    30_001,
    size=timeout_mask.sum()
)

# Cancelled transactions may have shorter processing times.

processing_times[transaction_statuses == 5] *= 0.65

fact_transactions["processing_time_ms"] = (
    np.clip(processing_times, 50, 30_000)
    .round()
    .astype(int)
)

print("Processing times generated successfully.")


# ============================================================
# 15. FINALIZE FACT TABLE STRUCTURE
# ============================================================

print("\n" + "=" * 60)
print("15. FINALIZE FACT TABLE STRUCTURE")
print("=" * 60)

fact_transactions = fact_transactions[[
    "transaction_id",
    "transaction_timestamp",
    "date_id",
    "channel_id",
    "user_id",
    "institution_id",
    "status_id",
    "amount",
    "currency",
    "processing_time_ms",
    "error_code_id"
]]

# Sort transactions chronologically.

fact_transactions = (
    fact_transactions
    .sort_values(
        "transaction_timestamp",
        kind="stable"
    )
    .reset_index(drop=True)
)

# Reassign sequential transaction identifiers.

fact_transactions["transaction_id"] = np.arange(
    1,
    N_TRANSACTIONS + 1,
    dtype=np.int64
)

print("\nFirst ten transaction records:")

print(
    fact_transactions.head(10)
    .to_string(index=False)
)

print(f"\nDataset dimensions: {fact_transactions.shape}")


# ============================================================
# 16. DATA QUALITY VALIDATION
# ============================================================

print("\n" + "=" * 60)
print("16. DATA QUALITY VALIDATION")
print("=" * 60)

# ------------------------------------------------------------
# 16.1. Dataset completeness and primary key validation
# ------------------------------------------------------------

assert len(fact_transactions) == N_TRANSACTIONS, (
    "Unexpected number of transaction records"
)

assert fact_transactions["transaction_id"].is_unique, (
    "Duplicate transaction identifiers detected"
)

assert not fact_transactions.isna().any().any(), (
    "Missing values detected in the transaction fact table"
)

print("Record count: PASSED")
print("Primary key uniqueness: PASSED")
print("Missing value validation: PASSED")


# ------------------------------------------------------------
# 16.2. Foreign key integrity
# ------------------------------------------------------------

foreign_keys = {
    "date_id": dim_date["date_id"],
    "channel_id": dim_channel["channel_id"],
    "user_id": dim_user["user_id"],
    "institution_id": dim_institution["institution_id"],
    "status_id": dim_status["status_id"],
    "error_code_id": dim_error_code["error_code_id"]
}

for column, valid_values in foreign_keys.items():

    assert fact_transactions[column].isin(
        valid_values
    ).all(), f"Invalid foreign key references: {column}"

    print(f"Foreign key {column}: PASSED")


# ------------------------------------------------------------
# 16.3. Transaction amount and latency validation
# ------------------------------------------------------------

assert (
    fact_transactions["amount"] > 0
).all(), "Invalid transaction amounts"

assert (
    fact_transactions["processing_time_ms"]
    .between(50, 30_000)
).all(), "Invalid processing times"

assert (
    fact_transactions["currency"] == CURRENCY
).all(), "Invalid transaction currency"

print("Transaction amount validation: PASSED")
print("Processing time validation: PASSED")
print("Currency validation: PASSED")


# ------------------------------------------------------------
# 16.4. Transaction date validation
# ------------------------------------------------------------

assert (
    fact_transactions["transaction_timestamp"]
    >= pd.Timestamp(START_DATE)
).all(), "Transactions before simulation start"

assert (
    fact_transactions["transaction_timestamp"]
    < pd.Timestamp(END_DATE) + pd.Timedelta(days=1)
).all(), "Transactions after simulation end"

expected_date_ids = (
    fact_transactions["transaction_timestamp"]
    .dt.strftime("%Y%m%d")
    .astype(int)
)

assert (
    fact_transactions["date_id"] == expected_date_ids
).all(), "Inconsistent date identifiers"

print("Transaction date range: PASSED")
print("Date key consistency: PASSED")


# ------------------------------------------------------------
# 16.5. User registration date validation
# ------------------------------------------------------------

registration_date_map = (
    dim_user
    .set_index("user_id")["registration_date"]
)

assigned_registration_dates = (
    fact_transactions["user_id"]
    .map(registration_date_map)
)

assert (
    fact_transactions["transaction_timestamp"]
    >= assigned_registration_dates
).all(), "Transactions before user registration detected"

print("User registration date validation: PASSED")


# ------------------------------------------------------------
# 16.6. Institution consistency validation
# ------------------------------------------------------------

expected_institutions = (
    fact_transactions["user_id"]
    .map(user_institution_map)
)

assert (
    fact_transactions["institution_id"]
    == expected_institutions
).all(), "User institution mismatch"

print("User institution consistency: PASSED")


# ------------------------------------------------------------
# 16.7. Status and error code consistency
# ------------------------------------------------------------

status_error_rules = {
    1: [0],
    2: [1, 2, 3],
    3: [5],
    4: [4],
    5: [6]
}

for status_id, allowed_errors in status_error_rules.items():

    status_mask = (
        fact_transactions["status_id"] == status_id
    )

    assert (
        fact_transactions.loc[
            status_mask,
            "error_code_id"
        ].isin(allowed_errors)
    ).all(), (
        f"Invalid error code for status {status_id}"
    )

print("Status and error code consistency: PASSED")

assert (
    fact_transactions.loc[
        fact_transactions["status_id"] == 4,
        "processing_time_ms"
    ] >= 10_000
).all(), "Invalid timeout processing times"

print("Timeout processing time validation: PASSED")

print("\nAll transaction validation checks passed.")


# ============================================================
# 17. EXPLORATORY BUSINESS STATISTICS
# ============================================================

print("\n" + "=" * 60)
print("17. EXPLORATORY BUSINESS STATISTICS")
print("=" * 60)

# Successful payments are separated from attempted payments.

successful_transactions = fact_transactions[
    fact_transactions["status_id"] == 1
]

success_rate = (
    len(successful_transactions)
    / len(fact_transactions)
    * 100
)

total_attempted_value = (
    fact_transactions["amount"].sum()
)

total_successful_value = (
    successful_transactions["amount"].sum()
)

print(f"Transaction attempts: {len(fact_transactions):,}")

print(
    f"Successful transactions: "
    f"{len(successful_transactions):,}"
)

print(
    f"Unsuccessful transactions: "
    f"{len(fact_transactions) - len(successful_transactions):,}"
)

print(f"Success rate: {success_rate:.2f}%")

print(
    f"Total attempted transaction value: "
    f"PLN {total_attempted_value:,.2f}"
)

print(
    f"Total successful transaction value: "
    f"PLN {total_successful_value:,.2f}"
)

print(
    f"Average successful transaction amount: "
    f"PLN {successful_transactions['amount'].mean():,.2f}"
)

print(
    f"Average processing time: "
    f"{fact_transactions['processing_time_ms'].mean():,.2f} ms"
)

print(
    f"Median processing time: "
    f"{fact_transactions['processing_time_ms'].median():,.2f} ms"
)

print(
    f"95th percentile processing time: "
    f"{fact_transactions['processing_time_ms'].quantile(0.95):,.2f} ms"
)

print(
    f"Unique transacting users: "
    f"{fact_transactions['user_id'].nunique():,}"
)


# ------------------------------------------------------------
# 17.1. Transaction status distribution
# ------------------------------------------------------------

print("\nTransaction status distribution:")

status_summary = (
    fact_transactions
    .groupby("status_id")
    .agg(
        transaction_count=("transaction_id", "count"),
        transaction_value=("amount", "sum"),
        avg_processing_time_ms=("processing_time_ms", "mean")
    )
    .reset_index()
    .merge(
        dim_status[["status_id", "status_name"]],
        on="status_id",
        validate="one_to_one"
    )
)

status_summary["transaction_share_pct"] = (
    status_summary["transaction_count"]
    / N_TRANSACTIONS
    * 100
)

print(status_summary.to_string(index=False))


# ------------------------------------------------------------
# 17.2. Payment channel distribution
# ------------------------------------------------------------

print("\nTransaction distribution by channel:")

channel_summary = (
    fact_transactions
    .groupby("channel_id")
    .agg(
        transaction_count=("transaction_id", "count"),
        transaction_value=("amount", "sum"),
        avg_amount=("amount", "mean"),
        avg_processing_time_ms=("processing_time_ms", "mean"),
        success_rate_pct=(
            "status_id",
            lambda x: (x == 1).mean() * 100
        )
    )
    .reset_index()
    .merge(
        dim_channel[["channel_id", "channel_name"]],
        on="channel_id",
        validate="one_to_one"
    )
)

print(channel_summary.to_string(index=False))


# ------------------------------------------------------------
# 17.3. Financial institution performance
# ------------------------------------------------------------

print("\nFinancial institution performance:")

institution_summary = (
    fact_transactions
    .groupby("institution_id")
    .agg(
        transaction_count=("transaction_id", "count"),
        avg_processing_time_ms=("processing_time_ms", "mean"),
        success_rate_pct=(
            "status_id",
            lambda x: (x == 1).mean() * 100
        )
    )
    .reset_index()
    .merge(
        dim_institution[
            ["institution_id", "institution_name"]
        ],
        on="institution_id",
        validate="one_to_one"
    )
)

print(institution_summary.to_string(index=False))


# ------------------------------------------------------------
# 17.4. Monthly transaction trend
# ------------------------------------------------------------

print("\nMonthly transaction volume:")

monthly_summary = (
    fact_transactions
    .assign(
        year_month=(
            fact_transactions["transaction_timestamp"]
            .dt.to_period("M")
        )
    )
    .groupby("year_month")
    .agg(
        transaction_count=("transaction_id", "count"),
        transaction_value=("amount", "sum"),
        success_rate_pct=(
            "status_id",
            lambda x: (x == 1).mean() * 100
        )
    )
    .reset_index()
)

print(monthly_summary.to_string(index=False))


# ============================================================
# 18. EXPORT TRANSACTION FACT TABLE
# ============================================================

print("\n" + "=" * 60)
print("18. EXPORT TRANSACTION FACT TABLE")
print("=" * 60)

OUTPUT_FILE = DATA_DIR / "fact_transactions.csv"

fact_transactions.to_csv(
    OUTPUT_FILE,
    index=False,
    float_format="%.2f",
    date_format="%Y-%m-%d %H:%M:%S"
)

file_size_mb = (
    OUTPUT_FILE.stat().st_size
    / (1024 ** 2)
)

print(f"Exported records: {len(fact_transactions):,}")
print(f"Output file: {OUTPUT_FILE}")
print(f"File size: {file_size_mb:.2f} MB")


# ============================================================
# 19. PROCESSING SUMMARY
# ============================================================

print("\n" + "=" * 60)
print("TRANSACTION GENERATION SUMMARY")
print("=" * 60)

print(f"Total transaction attempts: {N_TRANSACTIONS:,}")
print(f"Total columns: {fact_transactions.shape[1]}")

print(f"Successful transactions: {len(successful_transactions):,}")

print(
    f"Unsuccessful transactions: "
    f"{N_TRANSACTIONS - len(successful_transactions):,}"
)

print(f"Success rate: {success_rate:.2f}%")

print(
    f"Successful transaction value: "
    f"PLN {total_successful_value:,.2f}"
)

print(
    f"Active transacting users: "
    f"{fact_transactions['user_id'].nunique():,}"
)

print(f"Financial institutions: {len(dim_institution)}")
print(f"Payment channels: {len(dim_channel)}")
print(f"Simulated incidents: {len(INCIDENTS)}")
print(f"Random seed: {RANDOM_SEED}")

print(
    f"First transaction: "
    f"{fact_transactions['transaction_timestamp'].min()}"
)

print(
    f"Last transaction: "
    f"{fact_transactions['transaction_timestamp'].max()}"
)

print("Data quality validation: PASSED")
print(f"Output file size: {file_size_mb:.2f} MB")

print("\nSynthetic transaction generation completed successfully.")
print("=" * 60)


"""
Mobile Payments Analytics
Public Data Exploration

Author: Adam Chanuza

Purpose:
    Perform an initial exploratory data analysis (EDA)
    of quarterly BLIK statistics published by the
    National Bank of Poland (NBP).

Objectives:
    - Inspect the structure of the original Excel workbook.
    - Identify available worksheets and reporting periods.
    - Examine available transaction indicators.
    - Inspect data types and missing values.
    - Identify source rows required for data transformation.

Input:
    data/public/BLIK.xlsx

Output:
    Exploratory analysis results displayed in the console.

Note:
    This script does not modify or export source data.
    Data transformation is performed separately in
    prepare_public_data.py.
"""

from pathlib import Path

import pandas as pd


# ============================================================
# 1. CONFIGURATION
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[1]
FILE_PATH = PROJECT_ROOT / "data" / "public" / "BLIK.xlsx"

# Preserve the original worksheet name, including whitespace.

SHEET_NAME = "KWARTALNIE "


# ============================================================
# 2. SOURCE FILE VERIFICATION
# ============================================================

print("\n" + "=" * 60)
print("2. SOURCE FILE VERIFICATION")
print("=" * 60)

print(f"Source file: {FILE_PATH}")
print(f"File exists: {FILE_PATH.exists()}")

# Stop execution if the required source file is unavailable.

if not FILE_PATH.is_file():
    raise FileNotFoundError(
        f"Source workbook not found: {FILE_PATH}"
    )


# ============================================================
# 3. EXCEL WORKBOOK EXPLORATION
# ============================================================

print("\n" + "=" * 60)
print("3. EXCEL WORKBOOK EXPLORATION")
print("=" * 60)

# Inspect available worksheets before extracting data.

with pd.ExcelFile(FILE_PATH) as excel_file:

    print("\nAvailable worksheets:")

    for sheet in excel_file.sheet_names:
        print(f"- {sheet!r}")

    print(f"\nSelected worksheet: {SHEET_NAME!r}")

    # Load the quarterly worksheet without assigning headers.
    # The source workbook uses a wide reporting format.

    df = pd.read_excel(
        excel_file,
        sheet_name=SHEET_NAME,
        header=None
    )


# ============================================================
# 4. RAW DATASET STRUCTURE
# ============================================================

print("\n" + "=" * 60)
print("4. RAW DATASET STRUCTURE")
print("=" * 60)

print(f"Dataset dimensions: {df.shape}")
print(f"Number of rows: {df.shape[0]}")
print(f"Number of columns: {df.shape[1]}")

print("\nFirst ten rows:")
print(df.head(10))


# ============================================================
# 5. AVAILABLE INDICATORS AND REPORTING PERIODS
# ============================================================

print("\n" + "=" * 60)
print("5. INDICATORS AND REPORTING PERIODS")
print("=" * 60)

# The first three columns contain descriptive information
# about the indicators reported in the source workbook.

indicators = df.iloc[:, :3]

print("\nAvailable indicators:")
print(indicators.to_string())

# Quarterly reporting periods are stored in the first row,
# starting from the fourth column.

periods = df.iloc[0, 3:].tolist()

print("\nAvailable reporting periods:")
print(periods)

print(f"\nNumber of reporting periods: {len(periods)}")
print(f"First reporting period: {periods[0]}")
print(f"Last reporting period: {periods[-1]}")


# ============================================================
# 6. INITIAL DATA QUALITY ASSESSMENT
# ============================================================

print("\n" + "=" * 60)
print("6. INITIAL DATA QUALITY ASSESSMENT")
print("=" * 60)

# Inspect inferred data types.
# Mixed data types are expected in a reporting workbook.

print("\nColumn data types:")
print(df.dtypes.value_counts())

# Count missing cells in the original worksheet.
# Missing cells may represent structural gaps, unavailable
# historical statistics or empty reporting fields.

total_cells = df.size

missing_cells = df.isna().sum().sum()

missing_percentage = (
    missing_cells / total_cells * 100
)

print(f"\nTotal cells: {total_cells:,}")
print(f"Missing cells: {missing_cells:,}")
print(f"Missing cell percentage: {missing_percentage:.2f}%")


# ============================================================
# 7. KEY TRANSACTION INDICATORS
# ============================================================

print("\n" + "=" * 60)
print("7. KEY TRANSACTION INDICATORS")
print("=" * 60)

# Inspect selected source rows to identify indicators
# required for the analytical data model.
#
# Row indices are zero-based, following pandas conventions.

KEY_INDICATORS = {
    "Total transaction count": 8,
    "Total transaction value (PLN)": 3,
    "Contactless transaction count": 36,
    "Monday transaction share (%)": 55
}

for indicator_name, row_index in KEY_INDICATORS.items():

    raw_values = df.iloc[row_index, 3:].tolist()

    print(f"\n{indicator_name}")
    print(f"Source row index: {row_index}")
    print("Raw values:")
    print(raw_values)


# ============================================================
# 8. EXPLORATION SUMMARY
# ============================================================

print("\n" + "=" * 60)
print("PUBLIC DATA EXPLORATION SUMMARY")
print("=" * 60)

print(f"Source workbook: {FILE_PATH.name}")
print(f"Selected worksheet: {SHEET_NAME!r}")
print(f"Raw dataset dimensions: {df.shape}")
print(f"Reporting periods: {len(periods)}")
print(f"First period: {periods[0]}")
print(f"Last period: {periods[-1]}")
print(f"Total cells: {total_cells:,}")
print(f"Missing cells: {missing_cells:,}")
print(f"Missing cell percentage: {missing_percentage:.2f}%")

print("\nPublic data exploration completed successfully.")
print("The original source workbook remains unchanged.")
print("=" * 60)

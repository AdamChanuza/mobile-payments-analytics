import pandas as pd
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
FILE_PATH = PROJECT_ROOT / "data" / "public" / "BLIK.xlsx"

print(FILE_PATH)
print(FILE_PATH.exists())

excel_file = pd.ExcelFile(FILE_PATH)

print("\nAvailable sheets:")
print(excel_file.sheet_names)

df = pd.read_excel(
    FILE_PATH,
    sheet_name="KWARTALNIE ",
    header=None
)

print("\nDataset dimensions:")
print(df.shape)

print("\nFirst 10 rows:")
print(df.head(10))

print("\nAll available indicators:")
print(df.iloc[:, :3].to_string())

print("\nAvailable periods:")
print(df.iloc[0, 3:].tolist())

print("\nData types:")
print(df.dtypes.value_counts())

print("\nMissing values:")
print(df.isna().sum().sum())

print("\nTransaction count - raw values:")
print(df.iloc[8, 3:].tolist())

print("\nTransaction value - raw values:")
print(df.iloc[3, 3:].tolist())

print("\nContactless payments - raw values:")
print(df.iloc[36, 3:].tolist())

print("\nMonday transaction share - raw values:")
print(df.iloc[55, 3:].tolist())
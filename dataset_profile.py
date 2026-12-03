import pandas as pd
from datetime import datetime

# Load training labels
df = pd.read_csv("data/train.csv")

# Rename columns internally for easier analysis
df.columns = [
    "File Name",
    "Agreement Value",
    "Start Date",
    "End Date",
    "Renewal Notice",
    "Party One",
    "Party Two",
]

print("=" * 60)
print("DATASET QUALITY REPORT")
print("=" * 60)

print("\n1. DATASET OVERVIEW")
print(f"Total records: {len(df)}")
print(f"Total columns: {len(df.columns)}")

print("\n2. MISSING VALUES")
missing_values = df.isnull().sum()

for column, count in missing_values.items():
    print(f"{column}: {count}")

print("\n3. UNIQUE VALUES PER FIELD")

for column in df.columns:
    if column != "File Name":
        print(f"{column}: {df[column].nunique()} unique values")

print("\n4. DATE VALIDATION")

date_columns = ["Start Date", "End Date"]

for column in date_columns:
    invalid_dates = []

    for index, value in df[column].items():
        try:
            datetime.strptime(str(value), "%d.%m.%Y")
        except (ValueError, TypeError):
            invalid_dates.append((df.loc[index, "File Name"], value))

    print(f"\n{column}")
    print(f"Invalid dates: {len(invalid_dates)}")

    for filename, value in invalid_dates:
        print(f"  {filename} -> {value}")

print("\n5. DUPLICATE LABEL RECORDS")

metadata_columns = [
    "Agreement Value",
    "Start Date",
    "End Date",
    "Renewal Notice",
    "Party One",
    "Party Two",
]

duplicates = df[df.duplicated(subset=metadata_columns, keep=False)]

if duplicates.empty:
    print("No identical metadata records found.")
else:
    print("Potential duplicate records:")
    print(duplicates[["File Name"] + metadata_columns].to_string(index=False))

print("\n6. DATA TYPES")

print(df.dtypes)

print("\n" + "=" * 60)
print("ANALYSIS COMPLETE")
print("=" * 60)
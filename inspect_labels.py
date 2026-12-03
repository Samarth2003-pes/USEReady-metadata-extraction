
import pandas as pd
from pathlib import Path

train_data = pd.read_csv("data/train.csv")

print("Dataset shape:")
print(train_data.shape)

print("\nColumn names:")
print(train_data.columns.tolist())

print("\nTraining labels:")
print(train_data.to_string(index=False))


# Check whether every CSV entry has a matching document
train_folder = Path("data/train")

print("\n===== CHECKING CSV FILES =====")

for file_name in train_data["File Name"]:

    matches = [
        file for file in train_folder.iterdir()
        if file.stem == str(file_name).strip()
    ]

    if matches:
        print(f"[FOUND] {file_name} -> {matches[0].name}")
    else:
        print(f"[MISSING] {file_name}")

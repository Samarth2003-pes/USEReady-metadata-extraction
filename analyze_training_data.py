from pathlib import Path
import pandas as pd

from src.document_loader import load_document


TRAIN_DIR = Path("data/train")
LABELS_PATH = Path("data/train.csv")


labels = pd.read_csv(LABELS_PATH)

document_files = {
    file_path.stem: file_path
    for file_path in TRAIN_DIR.iterdir()
    if file_path.suffix.lower() in {".docx", ".png"}
}

print(f"Training labels: {len(labels)}")
print(f"Documents found: {len(document_files)}")
print("=" * 70)

for _, row in labels.iterrows():

    file_name = row["File Name"]
    file_path = document_files.get(file_name)

    print(f"\nDOCUMENT: {file_name}")

    if file_path is None:
        print("WARNING: Document file not found!")
        continue

    text = load_document(str(file_path))

    print(f"File type: {file_path.suffix}")
    print(f"Extracted text length: {len(text)}")

    print("\nGROUND-TRUTH METADATA:")

    for column in labels.columns:
        if column == "File Name":
            continue

        print(f"{column}: {row[column]}")

    print("-" * 70)
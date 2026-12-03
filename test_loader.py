from pathlib import Path
from src.document_loader import load_document


train_folder = Path("data/train")

# Find one DOCX and one PNG file
docx_files = list(train_folder.glob("*.docx"))
png_files = list(train_folder.glob("*.png"))

test_files = []

if docx_files:
    test_files.append(docx_files[0])

if png_files:
    test_files.append(png_files[0])


for file_path in test_files:

    print("=" * 60)
    print(f"File: {file_path.name}")

    text = load_document(str(file_path))

    print(f"Extracted characters: {len(text)}")
    print("\nFirst 300 characters:")
    print(text[:300])
    print()
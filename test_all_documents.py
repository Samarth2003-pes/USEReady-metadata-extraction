from pathlib import Path
from src.document_loader import load_document


train_folder = Path("data/train")

files = sorted(
    list(train_folder.glob("*.docx")) +
    list(train_folder.glob("*.png"))
)

print(f"Total documents found: {len(files)}")
print("-" * 60)

successful = 0
failed = 0

for file_path in files:

    try:
        text = load_document(str(file_path))

        if text.strip():
            print(f"[SUCCESS] {file_path.name} | {len(text)} characters")
            successful += 1
        else:
            print(f"[WARNING] {file_path.name} | Empty text")
            failed += 1

    except Exception as error:
        print(f"[FAILED] {file_path.name} | {error}")
        failed += 1


print("\n" + "=" * 60)
print("INGESTION SUMMARY")
print("=" * 60)
print(f"Total files : {len(files)}")
print(f"Successful  : {successful}")
print(f"Failed     : {failed}")

import json
from pathlib import Path

from src.document_loader import load_document
from src.date_analyzer import analyze_agreement_dates


TRAIN_DIR = Path("data/train")

supported_extensions = {".docx", ".png", ".jpg", ".jpeg"}

documents = sorted(
    file for file in TRAIN_DIR.iterdir()
    if file.suffix.lower() in supported_extensions
)

print(f"\nTotal documents found: {len(documents)}")

for index, file_path in enumerate(documents, start=1):
    print("\n" + "=" * 75)
    print(f"DOCUMENT {index}/{len(documents)}: {file_path.name}")
    print("=" * 75)

    try:
        document_text = load_document(str(file_path))
        result = analyze_agreement_dates(document_text)

        print("\nSTART DATE:", result.get("agreement_start_date"))
        print("START EVIDENCE:", result.get("start_date_evidence"))

        print("\nEND DATE:", result.get("agreement_end_date"))
        print("END EVIDENCE:", result.get("end_date_evidence"))

        print("\nREASONING:", result.get("reasoning"))

    except Exception as error:
        print("ERROR:", str(error))

print("\nDate analysis testing completed.")

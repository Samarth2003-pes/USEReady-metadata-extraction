
from pathlib import Path
import json

from src.document_loader import load_document
from src.extractor import extract_metadata


# ============================================================
# PROJECT CONFIGURATION
# ============================================================

TEST_FOLDER = Path("data/test")
OUTPUT_FOLDER = Path("outputs")

OUTPUT_FOLDER.mkdir(exist_ok=True)

PREDICTIONS_FILE = OUTPUT_FOLDER / "test_predictions.json"


# ============================================================
# PROCESS TEST DOCUMENTS
# ============================================================

def main():

    predictions = []

    test_files = sorted(
        path for path in TEST_FOLDER.iterdir()
        if path.is_file()
    )

    print("\n========== TEST DOCUMENT EXTRACTION ==========")
    print("Total test documents:", len(test_files))

    for index, file_path in enumerate(test_files, start=1):

        print(f"\nProcessing {index}/{len(test_files)}")
        print("File:", file_path.name)

        try:

            # Step 1: Extract text from DOCX or PNG
            document_text = load_document(str(file_path))

            if not document_text or not document_text.strip():
                print("Warning: No text extracted.")
                continue

            print("Text extraction successful.")
            print("Extracted characters:", len(document_text))

            # Step 2: Extract metadata using Gemini
            metadata = extract_metadata(document_text)

            # Step 3: Attach original filename
            result = {
                "File Name": file_path.stem,
                **metadata
            }

            predictions.append(result)

            print("Metadata extraction successful.")

        except Exception as error:

            print("Error processing document:", error)

    # ========================================================
    # SAVE PREDICTIONS
    # ========================================================

    with open(PREDICTIONS_FILE, "w", encoding="utf-8") as file:

        json.dump(
            predictions,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("\n========== EXTRACTION COMPLETED ==========")
    print("Successfully processed:", len(predictions))
    print("Total test documents:", len(test_files))
    print("Predictions saved to:", PREDICTIONS_FILE)


if __name__ == "__main__":
    main()

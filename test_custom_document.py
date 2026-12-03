
from pathlib import Path
import json
import sys

from src.document_loader import load_document
from src.extractor import extract_metadata


BASE_DIR = Path(__file__).resolve().parent
OUTPUT_FOLDER = BASE_DIR / "outputs"

OUTPUT_FOLDER.mkdir(exist_ok=True)


def main():

    if len(sys.argv) < 2:
        print("Usage: python test_custom_document.py <document_path>")
        return

    file_path = Path(sys.argv[1])

    if not file_path.is_absolute():
        file_path = (Path.cwd() / file_path).resolve()

    if not file_path.exists() or not file_path.is_file():
        print("[ERROR] Document not found:", file_path)
        return

    supported_extensions = {".docx", ".png", ".jpg", ".jpeg"}

    if file_path.suffix.lower() not in supported_extensions:
        print("[ERROR] Supported formats: DOCX, PNG, JPG, JPEG")
        return

    print("\n========== CUSTOM DOCUMENT EXTRACTION ==========")
    print("Document:", file_path.name)

    try:
        document_text = load_document(str(file_path))

        if not document_text or not document_text.strip():
            print("[ERROR] No text could be extracted from the document.")
            return

        print("[SUCCESS] Document text extracted.")
        print("[INFO] Sending document text for AI extraction...")

        metadata = extract_metadata(document_text)

        result = {
            "File Name": file_path.name,
            **metadata
        }

        output_file = OUTPUT_FOLDER / "custom_document_prediction.json"

        with open(output_file, "w", encoding="utf-8") as file:
            json.dump(result, file, indent=4, ensure_ascii=False)

        print("\n========== EXTRACTED METADATA ==========")

        for field, value in metadata.items():
            print(f"{field}: {value}")

        print("\n[SUCCESS] Extraction completed.")
        print("Output saved to:", output_file)

    except Exception as error:
        print("[ERROR] Extraction failed:", error)


if __name__ == "__main__":
    main()

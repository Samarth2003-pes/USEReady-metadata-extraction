
from pathlib import Path
import json
import time

from src.document_loader import load_document
from src.extractor import extract_metadata


BASE_DIR = Path(__file__).resolve().parent

TEST_FOLDER = BASE_DIR / "data" / "test"
OUTPUT_FOLDER = BASE_DIR / "outputs"

PREDICTIONS_FILE = OUTPUT_FOLDER / "test_predictions.json"

OUTPUT_FOLDER.mkdir(exist_ok=True)


def save_predictions(predictions):
    with open(PREDICTIONS_FILE, "w", encoding="utf-8") as file:
        json.dump(
            predictions,
            file,
            indent=4,
            ensure_ascii=False
        )


def main():

    test_files = sorted(
        path for path in TEST_FOLDER.iterdir()
        if path.is_file()
    )

    predictions = []

    print("\n========== TEST PREDICTION GENERATION ==========")
    print("Total test documents:", len(test_files))

    for file_path in test_files:

        print(f"\nProcessing: {file_path.name}")

        try:
            document_text = load_document(str(file_path))

            if not document_text or not document_text.strip():
                print("[WARNING] Empty document text")
                continue

            success = False

            for attempt in range(1, 4):

                try:
                    print(f"Extraction attempt {attempt}/3")

                    metadata = extract_metadata(document_text)

                    result = {
                        "File Name": file_path.name,
                        **metadata
                    }

                    predictions.append(result)

                    # Save after every successful document
                    save_predictions(predictions)

                    print("[SUCCESS] Prediction saved")
                    print("Agreement Value:", metadata.get("Agreement Value"))
                    print("Start Date:", metadata.get("Agreement Start Date"))
                    print("End Date:", metadata.get("Agreement End Date"))
                    print("Renewal Notice:", metadata.get("Renewal Notice (Days)"))
                    print("Party One:", metadata.get("Party One"))
                    print("Party Two:", metadata.get("Party Two"))

                    success = True
                    break

                except Exception as error:
                    print("[ERROR]", error)

                    if attempt < 3:
                        wait_seconds = attempt * 35
                        print(f"Retrying after {wait_seconds} seconds...")
                        time.sleep(wait_seconds)

            if not success:
                print("[FAILED] All retry attempts exhausted")

        except Exception as error:
            print("[FAILED] Document processing error:", error)

    print("\n========== GENERATION COMPLETED ==========")
    print("Total test documents:", len(test_files))
    print("Successful predictions:", len(predictions))
    print("Failed documents:", len(test_files) - len(predictions))
    print("Saved to:", PREDICTIONS_FILE)


if __name__ == "__main__":
    main()

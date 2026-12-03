
from pathlib import Path
import json
import time
import pandas as pd

from src.document_loader import load_document
from src.extractor import extract_metadata


BASE_DIR = Path(__file__).resolve().parent

TRAIN_FOLDER = BASE_DIR / "data" / "train"
LABELS_FILE = BASE_DIR / "data" / "train.csv"
OUTPUT_FOLDER = BASE_DIR / "outputs"

PREDICTIONS_FILE = OUTPUT_FOLDER / "train_predictions.json"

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

    train_df = pd.read_csv(LABELS_FILE)

    # Start fresh and regenerate all training predictions
    predictions = []
    completed_names = set()

    print("\n========== TRAINING PREDICTION GENERATION ==========")
    print("Starting fresh prediction generation.")

    for index, row in train_df.iterrows():

        file_name = str(row["File Name"]).strip()

        matching_files = [
            path for path in TRAIN_FOLDER.iterdir()
            if path.is_file() and path.stem == file_name
        ]

        if not matching_files:
            print(f"\n[SKIPPED] {file_name} | Source document missing")
            continue

        file_path = matching_files[0]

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
                        "File Name": file_name,
                        **metadata
                    }

                    predictions.append(result)
                    completed_names.add(file_name)

                    # Save immediately after successful extraction
                    save_predictions(predictions)

                    print("[SUCCESS] Prediction saved")
                    print("Party One:", metadata.get("Party One"))
                    print("Party Two:", metadata.get("Party Two"))

                    success = True
                    break

                except Exception as error:
                    print("[ERROR]", error)

                    if attempt < 3:
                        wait_seconds = attempt * 10
                        print(f"Retrying after {wait_seconds} seconds...")
                        time.sleep(wait_seconds)

            if not success:
                print("[FAILED] All retry attempts exhausted")

        except Exception as error:
            print("[FAILED] Document processing error:", error)

    print("\n========== GENERATION COMPLETED ==========")
    print("Total labeled documents:", len(train_df))
    print("Successful predictions:", len(predictions))
    print("Remaining documents:", len(train_df) - len(predictions))
    print("Saved to:", PREDICTIONS_FILE)


if __name__ == "__main__":
    main()

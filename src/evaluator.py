
import json
from pathlib import Path

import pandas as pd


# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent

TRAIN_CSV = BASE_DIR / "data" / "train.csv"
PREDICTIONS_FILE = BASE_DIR / "outputs" / "train_predictions.json"
OUTPUT_DIR = BASE_DIR / "outputs"

OUTPUT_DIR.mkdir(exist_ok=True)


# Map dataset columns to prediction fields
FIELD_MAPPING = {
    "Aggrement Value": "Agreement Value",
    "Aggrement Start Date": "Agreement Start Date",
    "Aggrement End Date": "Agreement End Date",
    "Renewal Notice (Days)": "Renewal Notice (Days)",
    "Party One": "Party One",
    "Party Two": "Party Two"
}


def normalize_value(value, field=None):
    """
    Normalize values for exact semantic comparison.

    Numeric fields are normalized so that 90 and 90.0
    are treated as equivalent.
    """

    if pd.isna(value):
        return None

    if field in ["Agreement Value", "Renewal Notice (Days)"]:
        try:
            number = float(value)

            if number.is_integer():
                return str(int(number))

            return str(number)

        except (ValueError, TypeError):
            return str(value).strip()

    return str(value).strip()


def main():
    # Check input files
    if not TRAIN_CSV.exists():
        raise FileNotFoundError(f"Training CSV not found: {TRAIN_CSV}")

    if not PREDICTIONS_FILE.exists():
        raise FileNotFoundError(
            f"Training predictions not found: {PREDICTIONS_FILE}"
        )

    # Load training labels
    train_df = pd.read_csv(TRAIN_CSV)

    # Load model predictions
    with open(PREDICTIONS_FILE, "r", encoding="utf-8") as file:
        predictions = json.load(file)

    predictions_df = pd.DataFrame(predictions)

    # Validate document identifier
    if "File Name" not in train_df.columns:
        raise ValueError("File Name column missing from train.csv")

    if "File Name" not in predictions_df.columns:
        raise ValueError("File Name missing from predictions JSON")

    # Create lookup using document filename
    predictions_lookup = {
        str(row["File Name"]).strip(): row
        for row in predictions
    }

    details = []
    summary = []

    total_documents = len(train_df)
    missing_documents = 0

    for _, actual_row in train_df.iterrows():

        file_name = str(actual_row["File Name"]).strip()

        predicted_row = predictions_lookup.get(file_name)

        if predicted_row is None:
            missing_documents += 1

        for actual_field, predicted_field in FIELD_MAPPING.items():

            actual_value = normalize_value(
                actual_row[actual_field],
                predicted_field
            )

            if predicted_row is None:
                predicted_value = None
            else:
                predicted_value = normalize_value(
                    predicted_row.get(predicted_field),
                    predicted_field
                )

            # Missing ground-truth values are excluded
            # because recall requires a known positive label.
            if actual_value is None:
                continue

            is_correct = (
                predicted_value is not None
                and actual_value == predicted_value
            )

            details.append({
                "File Name": file_name,
                "Field": predicted_field,
                "Actual Value": actual_value,
                "Predicted Value": predicted_value,
                "Correct": is_correct
            })

    details_df = pd.DataFrame(details)

    # Calculate per-field exact-match recall
    for field in FIELD_MAPPING.values():

        field_df = details_df[
            details_df["Field"] == field
        ]

        total_labels = len(field_df)
        correct_predictions = int(field_df["Correct"].sum())
        incorrect_predictions = total_labels - correct_predictions

        recall = (
            correct_predictions / total_labels
            if total_labels > 0 else 0
        )

        summary.append({
            "Field": field,
            "Correct": correct_predictions,
            "Incorrect": incorrect_predictions,
            "Total Labels": total_labels,
            "Recall": round(recall, 4),
            "Recall Percentage": round(recall * 100, 2)
        })

    summary_df = pd.DataFrame(summary)

    # Save reports
    details_df.to_csv(
        OUTPUT_DIR / "evaluation_details.csv",
        index=False
    )

    summary_df.to_csv(
        OUTPUT_DIR / "evaluation_summary.csv",
        index=False
    )

    print("\n========== DATASET COVERAGE ==========")
    print("Total labeled documents:", total_documents)
    print("Documents with predictions:", len(predictions_lookup))
    print("Missing documents:", missing_documents)

    print("\n========== FIELD-WISE RECALL ==========")
    print(summary_df.to_string(index=False))

    print("\nEvaluation reports saved:")
    print(OUTPUT_DIR / "evaluation_details.csv")
    print(OUTPUT_DIR / "evaluation_summary.csv")


if __name__ == "__main__":
    main()

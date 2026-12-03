
from pathlib import Path
import json
import re
import pandas as pd
from decimal import Decimal, InvalidOperation


BASE_DIR = Path(__file__).resolve().parent

LABELS_FILE = BASE_DIR / "data" / "test.csv"
PREDICTIONS_FILE = BASE_DIR / "outputs" / "test_predictions.json"
OUTPUT_FILE = BASE_DIR / "outputs" / "test_evaluation_details.csv"


FIELD_MAPPING = {
    "Agreement Value": "Aggrement Value",
    "Agreement Start Date": "Aggrement Start Date",
    "Agreement End Date": "Aggrement End Date",
    "Renewal Notice (Days)": "Renewal Notice (Days)",
    "Party One": "Party One",
    "Party Two": "Party Two",
}


def is_missing(value):
    return pd.isna(value) or str(value).strip().lower() in {
        "", "none", "nan", "null"
    }


def normalize_value(value, field):
    if is_missing(value):
        return None

    value = str(value).strip()

    if field in {"Agreement Value", "Renewal Notice (Days)"}:
        try:
            return Decimal(value.replace(",", "").replace("₹", "").strip())
        except InvalidOperation:
            return value.lower()

    if field in {"Agreement Start Date", "Agreement End Date"}:
        for fmt in ("%d.%m.%Y", "%d/%m/%Y", "%d-%m-%Y"):
            try:
                return pd.to_datetime(value, format=fmt).strftime("%d.%m.%Y")
            except ValueError:
                continue
        return value.lower()

    # Ignore differences in capitalization, spaces and punctuation
    return re.sub(r"[^a-z0-9]", "", value.lower())


def normalize_filename(filename):
    name = Path(filename).name.lower()

    for extension in (
        ".pdf.docx",
        ".docx",
        ".png",
        ".jpg",
        ".jpeg",
        ".pdf"
    ):
        if name.endswith(extension):
            name = name[:-len(extension)]
            break

    return name


def main():
    labels = pd.read_csv(LABELS_FILE)

    with open(PREDICTIONS_FILE, "r", encoding="utf-8") as file:
        predictions = json.load(file)

    prediction_lookup = {
        normalize_filename(item["File Name"]): item
        for item in predictions
    }

    details = []

    print("\n========== TEST DATASET EVALUATION ==========")

    for _, row in labels.iterrows():
        file_name = str(row["File Name"]).strip()

        prediction = prediction_lookup.get(
            normalize_filename(file_name), {}
        )

        result = {"File Name": file_name}

        for predicted_field, label_field in FIELD_MAPPING.items():
            expected = row[label_field]
            actual = prediction.get(predicted_field)

            expected_normalized = normalize_value(
                expected, predicted_field
            )
            actual_normalized = normalize_value(
                actual, predicted_field
            )

            correct = (
                expected_normalized is not None
                and actual_normalized is not None
                and expected_normalized == actual_normalized
            )

            result[f"{predicted_field} - Expected"] = expected
            result[f"{predicted_field} - Predicted"] = actual
            result[f"{predicted_field} - Correct"] = correct

        details.append(result)

    details_df = pd.DataFrame(details)

    OUTPUT_FILE.parent.mkdir(exist_ok=True)
    details_df.to_csv(OUTPUT_FILE, index=False)

    print("\nPER-FIELD RECALL")
    print("-" * 55)

    for field in FIELD_MAPPING:
        correct_column = f"{field} - Correct"

        correct_count = int(details_df[correct_column].sum())
        total_count = len(details_df)

        recall = (
            correct_count / total_count
            if total_count else 0
        )

        print(
            f"{field}: {correct_count}/{total_count} "
            f"= {recall:.2%}"
        )

    print("\nDetailed comparison saved to:")
    print(OUTPUT_FILE)

    print("\n========== EVALUATION COMPLETED ==========")


if __name__ == "__main__":
    main()

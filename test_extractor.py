
from pathlib import Path
import json
import re
import pandas as pd
from decimal import Decimal, InvalidOperation
from datetime import datetime


# ============================================================
# 1. PROJECT PATHS
# ============================================================

TRAIN_FOLDER = Path("data/train")
LABELS_FILE = Path("data/train_corrected.csv")
# LABELS_FILE = Path("data/train.csv")

PREDICTIONS_FILE = Path("outputs/train_predictions.json")
OUTPUT_FOLDER = Path("outputs")

OUTPUT_FOLDER.mkdir(exist_ok=True)


# ============================================================
# 2. FIELD MAPPING
# ============================================================

field_mapping = {
    "Agreement Value": "Aggrement Value",
    "Agreement Start Date": "Aggrement Start Date",
    "Agreement End Date": "Aggrement End Date",
    "Renewal Notice (Days)": "Renewal Notice (Days)",
    "Party One": "Party One",
    "Party Two": "Party Two"
}

numeric_fields = {
    "Agreement Value",
    "Renewal Notice (Days)"
}

date_fields = {
    "Agreement Start Date",
    "Agreement End Date"
}


# ============================================================
# 3. HELPER FUNCTIONS
# ============================================================

def is_missing(value):
    """Check whether a value is missing."""
    if value is None:
        return True

    try:
        return bool(pd.isna(value))
    except (TypeError, ValueError):
        return False


def clean_text(value):
    """Convert a value to text and trim surrounding whitespace."""
    if is_missing(value):
        return ""

    return str(value).strip()


def numeric_value(value):
    """Convert comparable numeric values to Decimal."""
    if is_missing(value):
        return None

    cleaned = str(value).strip()

    cleaned = cleaned.replace(",", "")
    cleaned = cleaned.replace("₹", "")
    cleaned = cleaned.replace("Rs.", "")
    cleaned = cleaned.replace("Rs", "")
    cleaned = cleaned.strip()

    try:
        return Decimal(cleaned)
    except (InvalidOperation, ValueError):
        return None


def raw_exact_match(field, expected, predicted):
    """
    Compare exact values.

    Numeric fields are compared numerically, so 15.0 and 15
    are treated as equal.

    Dates and party names are compared as exact strings.
    """
    if is_missing(expected) or is_missing(predicted):
        return False

    if field in numeric_fields:
        expected_number = numeric_value(expected)
        predicted_number = numeric_value(predicted)

        if expected_number is None or predicted_number is None:
            return False

        return expected_number == predicted_number

    return str(expected) == str(predicted)


def trimmed_exact_match(expected, predicted):
    """Compare values after trimming surrounding whitespace."""
    expected = clean_text(expected)
    predicted = clean_text(predicted)

    if not expected or not predicted:
        return False

    return expected == predicted


def normalize_party_name(value):
    """
    Normalize punctuation, whitespace and honorifics
    in party names for evaluation.
    """
    if is_missing(value):
        return ""

    value = str(value).lower().strip()

    value = re.sub(
        r'\b(mr|mrs|ms|miss|sri|shri|smt|dr|prof)\.?\s*',
        '',
        value
    )

    value = re.sub(r'[^a-z0-9]', '', value)

    return value


def normalized_match(field, expected, predicted):
    """Normalize values before comparing."""

    if field in numeric_fields:

        expected_number = numeric_value(expected)
        predicted_number = numeric_value(predicted)

        if expected_number is None or predicted_number is None:
            return False

        return expected_number == predicted_number

    if field in {"Party One", "Party Two"}:

        expected_name = normalize_party_name(expected)
        predicted_name = normalize_party_name(predicted)

        return (
            expected_name != ""
            and expected_name == predicted_name
        )

    return trimmed_exact_match(expected, predicted)


def valid_date(value):
    """Check whether a date follows DD.MM.YYYY and is a real date."""
    if is_missing(value):
        return False

    try:
        datetime.strptime(str(value).strip(), "%d.%m.%Y")
        return True
    except ValueError:
        return False


# ============================================================
# 4. LOAD TRAINING LABELS AND PREDICTIONS
# ============================================================

train_data = pd.read_csv(LABELS_FILE)

if not PREDICTIONS_FILE.exists():
    raise FileNotFoundError(
        "Training predictions not found. "
        "Run the extraction process first."
    )

with open(PREDICTIONS_FILE, "r", encoding="utf-8") as file:
    predictions = json.load(file)


prediction_map = {
    item["File Name"]: item
    for item in predictions
}


# ============================================================
# 5. DATASET COVERAGE
# ============================================================

available_files = {
    path.stem
    for path in TRAIN_FOLDER.iterdir()
    if path.is_file()
}

labeled_files = set(train_data["File Name"].astype(str))

prediction_files = set(prediction_map)

processed_files = labeled_files.intersection(prediction_files)

missing_documents = labeled_files - available_files
missing_predictions = labeled_files - prediction_files


print("\n========== DATASET COVERAGE ==========")

print("Total labeled documents:", len(train_data))
print("Available source documents:", len(labeled_files & available_files))
print("Documents with predictions:", len(processed_files))
print("Missing source documents:", len(missing_documents))
print("Missing predictions:", len(missing_predictions))


if missing_documents:
    print("\nDocuments missing from data/train:")

    for name in sorted(missing_documents):
        print(" -", name)


if missing_predictions:
    print("\nDocuments without predictions:")

    for name in sorted(missing_predictions):
        print(" -", name)


# ============================================================
# 6. INITIALIZE EVALUATION COUNTERS
# ============================================================

results = {
    field: {
        "raw_correct": 0,
        "trimmed_correct": 0,
        "normalized_correct": 0,
        "total": 0,
        "processed_total": 0,
        "raw_processed_correct": 0,
        "trimmed_processed_correct": 0,
        "normalized_processed_correct": 0
    }
    for field in field_mapping
}

comparison_details = []


# ============================================================
# 7. FIELD-BY-FIELD EVALUATION
# ============================================================

for _, row in train_data.iterrows():

    file_name = str(row["File Name"])

    prediction = prediction_map.get(file_name, {})

    has_prediction = file_name in prediction_map

    for output_field, csv_field in field_mapping.items():

        expected = row[csv_field]
        predicted = prediction.get(output_field)

        if is_missing(expected):
            continue

        # Numeric-aware exact comparison
        raw_exact = raw_exact_match(
            output_field,
            expected,
            predicted
        )

        trimmed_exact = trimmed_exact_match(
            expected,
            predicted
        )

        normalized = normalized_match(
            output_field,
            expected,
            predicted
        )

        results[output_field]["total"] += 1

        if raw_exact:
            results[output_field]["raw_correct"] += 1

        if trimmed_exact:
            results[output_field]["trimmed_correct"] += 1

        if normalized:
            results[output_field]["normalized_correct"] += 1

        if has_prediction:

            results[output_field]["processed_total"] += 1

            if raw_exact:
                results[output_field]["raw_processed_correct"] += 1

            if trimmed_exact:
                results[output_field]["trimmed_processed_correct"] += 1

            if normalized:
                results[output_field]["normalized_processed_correct"] += 1

        comparison_details.append({
            "File Name": file_name,
            "Field": output_field,
            "Expected": clean_text(expected),
            "Predicted": clean_text(predicted),
            "Raw Exact Match": raw_exact,
            "Trimmed Exact Match": trimmed_exact,
            "Normalized Match": normalized,
            "Document Has Prediction": has_prediction
        })


# ============================================================
# 8. DISPLAY PER-FIELD RECALL
# ============================================================

print("\n========== PER-FIELD RECALL ==========")

for field, values in results.items():

    total = values["total"]
    processed_total = values["processed_total"]

    raw_correct = values["raw_correct"]
    trimmed_correct = values["trimmed_correct"]
    normalized_correct = values["normalized_correct"]

    raw_recall = (
        raw_correct / total * 100 if total else 0
    )

    trimmed_recall = (
        trimmed_correct / total * 100 if total else 0
    )

    normalized_recall = (
        normalized_correct / total * 100 if total else 0
    )

    raw_processed = values["raw_processed_correct"]
    trimmed_processed = values["trimmed_processed_correct"]
    normalized_processed = values["normalized_processed_correct"]

    raw_processed_recall = (
        raw_processed / processed_total * 100
        if processed_total else 0
    )

    trimmed_processed_recall = (
        trimmed_processed / processed_total * 100
        if processed_total else 0
    )

    normalized_processed_recall = (
        normalized_processed / processed_total * 100
        if processed_total else 0
    )

    print(f"\n{field}")

    print(
        f"Exact value recall: "
        f"{raw_correct}/{total} ({raw_recall:.2f}%)"
    )

    print(
        f"Trimmed exact recall: "
        f"{trimmed_correct}/{total} ({trimmed_recall:.2f}%)"
    )

    print(
        f"Normalized recall: "
        f"{normalized_correct}/{total} ({normalized_recall:.2f}%)"
    )

    print(
        f"Available-document exact value recall: "
        f"{raw_processed}/{processed_total} "
        f"({raw_processed_recall:.2f}%)"
    )

    print(
        f"Available-document trimmed exact recall: "
        f"{trimmed_processed}/{processed_total} "
        f"({trimmed_processed_recall:.2f}%)"
    )

    print(
        f"Available-document normalized recall: "
        f"{normalized_processed}/{processed_total} "
        f"({normalized_processed_recall:.2f}%)"
    )


# ============================================================
# 9. CHECK INVALID DATES IN LABELS AND PREDICTIONS
# ============================================================

print("\n========== DATE QUALITY CHECK ==========")

invalid_dates = []

for _, row in train_data.iterrows():

    file_name = str(row["File Name"])

    prediction = prediction_map.get(file_name, {})

    for output_field, csv_field in field_mapping.items():

        if output_field not in date_fields:
            continue

        expected = row[csv_field]
        predicted = prediction.get(output_field)

        if not is_missing(expected) and not valid_date(expected):

            invalid_dates.append({
                "File Name": file_name,
                "Source": "Training Label",
                "Field": output_field,
                "Value": clean_text(expected)
            })

        if not is_missing(predicted) and not valid_date(predicted):

            invalid_dates.append({
                "File Name": file_name,
                "Source": "Model Prediction",
                "Field": output_field,
                "Value": clean_text(predicted)
            })


if invalid_dates:

    print("Invalid dates found:")

    for item in invalid_dates:

        print(
            f"{item['File Name']} | "
            f"{item['Source']} | "
            f"{item['Field']} | "
            f"{item['Value']}"
        )

else:
    print("No invalid dates found.")


# ============================================================
# 10. SAVE DETAILED COMPARISONS
# ============================================================

details_path = OUTPUT_FOLDER / "evaluation_details.csv"

pd.DataFrame(comparison_details).to_csv(
    details_path,
    index=False
)


# ============================================================
# 11. SAVE EVALUATION SUMMARY
# ============================================================

summary = []

for field, values in results.items():

    total = values["total"]
    processed_total = values["processed_total"]

    raw_correct = values["raw_correct"]
    trimmed_correct = values["trimmed_correct"]
    normalized_correct = values["normalized_correct"]

    summary.append({

        "Field": field,

        "Total Labels": total,

        "Exact Value Correct": raw_correct,

        "Exact Value Recall (%)": round(
            raw_correct / total * 100, 2
        ) if total else 0,

        "Trimmed Exact Correct": trimmed_correct,

        "Trimmed Exact Recall (%)": round(
            trimmed_correct / total * 100, 2
        ) if total else 0,

        "Normalized Correct": normalized_correct,

        "Normalized Recall (%)": round(
            normalized_correct / total * 100, 2
        ) if total else 0,

        "Available Documents": processed_total,

        "Available Exact Value Recall (%)": round(
            values["raw_processed_correct"] /
            processed_total * 100, 2
        ) if processed_total else 0,

        "Available Trimmed Exact Recall (%)": round(
            values["trimmed_processed_correct"] /
            processed_total * 100, 2
        ) if processed_total else 0,

        "Available Normalized Recall (%)": round(
            values["normalized_processed_correct"] /
            processed_total * 100, 2
        ) if processed_total else 0
    })


summary_path = OUTPUT_FOLDER / "evaluation_summary.csv"

pd.DataFrame(summary).to_csv(
    summary_path,
    index=False
)


# ============================================================
# 12. COMPLETION
# ============================================================

print("\n========== EVALUATION COMPLETED ==========")

print("Detailed comparisons:", details_path)
print("Evaluation summary:", summary_path)

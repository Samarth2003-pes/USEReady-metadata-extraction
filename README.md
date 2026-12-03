# AI-Based Metadata Extraction from Rental Agreements

## 1. Project Overview

This project implements an AI-based system to automatically extract structured metadata from rental agreements, regardless of differences in document layout or format.

Rental agreements often contain the same information in different sections and wording. Extracting this information using fixed templates or predefined positions can be difficult.

The objective is to build a system that understands document content and extracts the following six metadata fields:

| Field | Description |
|---|---|
| Agreement Value | Monthly rental amount |
| Agreement Start Date | Commencement date of the agreement |
| Agreement End Date | Expiry date of the agreement |
| Renewal Notice (Days) | Applicable termination or non-renewal notice period in days |
| Party One | Landlord, lessor, or owner |
| Party Two | Tenant, lessee, or resident |

The system supports DOCX documents and scanned document images (PNG/JPG).

## 2. Technical Approach

The solution uses a pretrained Google Gemini Large Language Model (LLM) to interpret rental agreement content and extract the required metadata.

Instead of relying on fixed document templates, the model uses the surrounding context and meaning of the agreement to identify the required information.

**Note:** Gemini is used through its API as a pretrained model. This project does not perform model fine-tuning or train a new language model on the supplied dataset.

### Extraction Workflow

```text
             Rental Agreement
                    |
                    v
             Document Loading
                    |
           +--------+--------+
           |                 |
           v                 v
        DOCX File       Scanned Image
           |                 |
           v                 v
     Text Extraction        OCR
           |                 |
           +--------+--------+
                    |
                    v
              Extracted Text
                    |
                    v
            Gemini Date Analysis
                    |
                    v
          Gemini Metadata Extraction
                    |
                    v
             Structured JSON
                    |
                    v
             Name Normalization
                    |
                    v
              Prediction Results
                    |
                    v
                 Evaluation
```

### How the System Works

The system follows these steps to process a rental agreement:

1. **Document Input:** The system reads a DOCX document or a scanned image (PNG/JPG).
2. **Text Extraction:** Text is extracted from DOCX files using `python-docx`. Scanned images are processed using Tesseract OCR.
3. **Date Analysis:** The extracted text is passed to the Gemini-based date analyzer, which identifies execution, commencement, and expiry dates and interprets clearly stated agreement durations.
4. **Metadata Extraction:** The document text is passed to the Gemini model, which identifies the six required metadata fields using their contractual context.
5. **Name Normalization:** Honorifics are removed from party names while preserving actual names, initials, and punctuation.
6. **Structured Output:** The extracted metadata is stored in JSON format.
7. **Evaluation:** Predictions are compared against the ground-truth CSV values, and per-field recall is calculated.

### Document Processing

- **DOCX:** `python-docx` extracts text from digital Word documents.
- **Scanned images:** Tesseract OCR, accessed through `pytesseract`, converts image-based text into machine-readable text.

### AI-Based Metadata Extraction

The extracted document text is passed to Gemini using field-specific instructions and a structured JSON schema.

The extraction process includes:

- Identifying monthly rent while distinguishing it from deposits and advance payments.
- Identifying landlord and tenant names using their contractual roles.
- Extracting applicable notice periods from termination and renewal clauses.
- Returning null when information cannot be determined reliably.

### Separate Date Analysis

Agreement date extraction is handled separately in `src/date_analyzer.py`.

This stage identifies relevant dates and their roles, such as execution, commencement, and expiry dates.

It also interprets contractual duration clauses when an explicit expiry date is unavailable. For example, an explicitly stated 11-month rental period can be used to determine the corresponding expiry date when the commencement date is clear.

The resulting dates are passed to the main extraction stage and used as the authoritative date values.

### Name Normalization

The `normalize_party_name()` function removes honorifics such as Mr., Mrs., Sri., and Dr., while preserving actual names, initials, and punctuation.

## 3. Technologies Used

| Technology | Purpose |
|---|---|
| Python 3.13.5 | Main programming language |
| Google Gemini 3.5 Flash Lite | AI-based metadata extraction |
| google-genai | Gemini API integration |
| python-docx | DOCX text extraction |
| Tesseract OCR | Scanned document text recognition |
| pytesseract | Python OCR interface |
| Pillow | Image processing |
| Pandas | Dataset handling and evaluation |
| python-dotenv | Environment variable management |
| JSON | Structured extraction output |

## 4. Project Structure

```text
useready-metadata-extraction/
│
├── config/
│
├── data/
│   ├── train/
│   ├── test/
│   ├── train.csv
│   ├── train_corrected.csv
│   └── test.csv
│
├── outputs/
│   ├── train_predictions.json
│   ├── test_predictions.json
│   ├── evaluation_details.csv
│   ├── evaluation_summary.csv
│   ├── test_evaluation_details.csv
│   └── custom_document_prediction.json
│
├── src/
│   ├── document_loader.py
│   ├── ocr.py
│   ├── extractor.py
│   ├── evaluator.py
│   ├── utils.py
│   └── date_analyzer.py
│
├── analyze_training_data.py
├── compare_duplicates.py
├── dataset_profile.py
├── evaluate_test.py
├── generate_test_predictions.py
├── generate_train_predictions.py
├── inspect_document.py
├── inspect_labels.py
├── main.py
├── test_all_documents.py
├── test_custom_document.py
├── test_date_analysis.py
├── test_docx.py
├── test_extractor.py
├── test_gemini.py
├── test_images.py
├── test_loader.py
├── test_ocr.py
│
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

**Important files:**

- `src/document_loader.py` – Loads documents and extracts their text.
- `src/ocr.py` – Handles OCR processing.
- `src/extractor.py` – Implements Gemini-based extraction of the six metadata fields.
- `src/date_analyzer.py` – Performs separate agreement date analysis.
- `src/evaluator.py` – Supports evaluation of extraction results.
- `src/utils.py` – Contains supporting utility functions.
- `generate_train_predictions.py` – Generates predictions for training documents.
- `generate_test_predictions.py` – Generates predictions for test documents.
- `test_extractor.py` – Evaluates training predictions.
- `evaluate_test.py` – Evaluates test predictions against the supplied labels.
- `test_custom_document.py` – Tests extraction on an individual custom document.

## 5. Installation and Execution

### Prerequisites

- Python 3.13.5 or a compatible Python version.
- Tesseract OCR installed on the system (required for scanned images).
- A valid Google Gemini API key.
- Internet connection for Gemini API access.

### Step 1: Create a Virtual Environment

```powershell
python -m venv .venv
```

Activate it:

```powershell
.\.venv\Scripts\Activate.ps1
```

### Step 2: Install Dependencies

```powershell
pip install -r requirements.txt
```

### Step 3: Configure the API Key

Create a `.env` file in the project root directory:

```env
GEMINI_API_KEY=your_actual_gemini_api_key
```

Use your own API key. Do not commit `.env` to GitHub.

### Step 4: Configure Tesseract OCR

Install Tesseract OCR and ensure that its executable path is correctly configured in the document-loading/OCR implementation.

For DOCX documents, Tesseract is not required. It is required when processing scanned images.

---

## 6. How to Test the System

**The project provides TWO ways to test the metadata extraction system.**

### Method 1: Test Using the Provided Dataset (Batch Evaluation)

This method processes the documents available in `data/test/`, generates predictions for all test documents, and evaluates the results against the expected metadata in `data/test.csv`.

**Step 1: Generate Test Predictions**

Run:

```powershell
python generate_test_predictions.py
```

The script processes the test documents and extracts all six metadata fields.

Output:

```text
outputs/test_predictions.json
```

**Step 2: Evaluate the Predictions**

Run:

```powershell
python evaluate_test.py
```

This compares the generated predictions against the ground-truth values in `data/test.csv` and calculates recall separately for each metadata field.

Output:

```text
outputs/test_evaluation_details.csv
```

**Step 3: View the Results**

Open:

- `outputs/test_predictions.json` – Contains the extracted metadata for each test document.
- `outputs/test_evaluation_details.csv` – Contains expected values, predicted values, and correctness information for each field.

The terminal also displays the per-field recall results.

**Commands to reproduce dataset evaluation:**

```powershell
python generate_test_predictions.py
python evaluate_test.py
```

The prediction-generation command calls the Gemini API. The evaluation command uses the predictions already saved in the output JSON file.

### Method 2: Test Using Your Own Rental Agreement (Custom Document Testing)

This method allows users to test the system with a new rental agreement without adding the document to the training or test datasets.

No CSV file or expected metadata labels are required for this method.

**Supported document formats:**

- DOCX
- PNG
- JPG
- JPEG

**Step 1: Prepare a Document**

Select any rental agreement in one of the supported formats.

**Step 2: Run the Custom Document Testing Script**

Execute:

```powershell
python test_custom_document.py "C:\path\to\your\rental_agreement.docx"
```

Replace the example path with the actual location of your document.

For a scanned image, use:

```powershell
python test_custom_document.py "C:\path\to\your\rental_agreement.png"
```

**Step 3: View the Extracted Metadata**

The script:

1. Loads the supplied document.
2. Extracts text from a DOCX file or performs OCR on a scanned image.
3. Sends the extracted text to the Gemini model.
4. Extracts the six required metadata fields.
5. Displays the extracted values in the terminal.
6. Saves the prediction in JSON format.

Example terminal output:

```text
========== CUSTOM DOCUMENT EXTRACTION ==========

Document: rental_agreement.docx

[SUCCESS] Document text extracted.
[INFO] Sending document text for AI extraction...

========== EXTRACTED METADATA ==========

Agreement Value: 18500
Agreement Start Date: 01.01.2027
Agreement End Date: 30.11.2027
Renewal Notice (Days): 45
Party One: Ananya Rao
Party Two: Rohan Mehta

[SUCCESS] Extraction completed.

Output saved to:
outputs/custom_document_prediction.json
```

The values above illustrate the expected output format using a sample agreement. Actual extracted values depend on the supplied document.

**Step 4: View the JSON Output**

Open:

```text
outputs/custom_document_prediction.json
```

This file contains the extracted metadata from the custom document.

**Important:** Custom document testing performs extraction only. It does not calculate recall because no ground-truth labels are supplied for the custom document.

The custom document script saves its latest result to `outputs/custom_document_prediction.json`, replacing the previous custom prediction when run again.

### Difference Between the Two Testing Methods

| Feature | Dataset Testing | Custom Document Testing |
|---|---|---|
| Input | Documents in `data/test/` | User-supplied document |
| Supports DOCX | Yes | Yes |
| Supports scanned images | Yes | Yes |
| Requires CSV labels | Yes | No |
| Processes multiple documents | Yes | One document per run |
| Generates metadata | Yes | Yes |
| Calculates recall | Yes | No |
| Output | `test_predictions.json` | `custom_document_prediction.json` |

Both methods use the same document-loading and AI-based metadata extraction pipeline.

## 7. Evaluation Methodology and Results

The system is evaluated against the ground-truth metadata provided in the CSV files.

The assignment specifies recall as the evaluation metric.

### Recall Formula

\[
\text{Recall} =
\frac{\text{True Positives}}
{\text{True Positives}+\text{False Negatives}}
\times 100
\]

A prediction is considered correct when it matches the expected field value after the applicable normalization. Missing or mismatched values are counted as incorrect.

The evaluation scripts normalize numeric values, dates, and names before comparison to avoid treating harmless formatting differences as extraction errors.

### How Recall Is Evaluated

Each extracted field is compared with its corresponding ground-truth value in `data/test.csv`.

The evaluation process:

1. Reads the expected metadata from the test CSV.
2. Reads the generated predictions from `outputs/test_predictions.json`.
3. Matches each prediction with the corresponding document.
4. Normalizes values before comparison:
   - Numeric values are compared in a consistent numeric format.
   - Dates are compared using supported date formats.
   - Party names are normalized to ignore differences in punctuation, spacing, and letter case.
5. Counts correct and incorrect predictions for each field.
6. Calculates recall separately for all six metadata fields.

A missing or mismatched prediction is counted as incorrect.

The overall field-level recall is calculated using the total number of correct field predictions divided by the total number of expected field predictions.

### Test Dataset Results

All four test documents were processed successfully.

| Metadata Field | Correct | Total | Recall |
|---|---:|---:|---:|
| Agreement Value | 4 | 4 | 100% |
| Agreement Start Date | 4 | 4 | 100% |
| Agreement End Date | 3 | 4 | 75% |
| Renewal Notice (Days) | 4 | 4 | 100% |
| Party One | 4 | 4 | 100% |
| Party Two | 4 | 4 | 100% |

**Overall field-level recall:**

\[
\frac{23}{24}\times100 = 95.83\%
\]

The evaluation covers four test documents and six metadata fields per document, resulting in 24 field-level comparisons.

### Mismatch Analysis

One mismatch was identified in the test evaluation.

For `95980236-Rental-Agreement`:

- Expected end date: `31.03.2011`
- Predicted end date: `28.02.2011`
- Agreement start date: `01.04.2010`
- Stated agreement duration: 11 months.

The predicted date follows the 11-month duration stated in the source agreement. The supplied test CSV specifies a different date, indicating a possible ground-truth inconsistency.

The original test CSV and prediction were retained unchanged. The reported recall is calculated against the supplied test labels.

## 8. Limitations and Conclusion

### Limitations

- OCR accuracy depends on scan quality and document clarity.
- Ambiguous or incomplete contractual clauses may require manual verification.
- Generative AI responses can vary in ambiguous cases.
- The system requires Gemini API access and a valid API key.
- The test dataset contains only four documents, so the reported recall should not be interpreted as a guarantee of performance on larger datasets.

### Conclusion

This project demonstrates an AI-based approach to extracting structured metadata from rental agreements with varying formats and layouts.

By combining DOCX text extraction, OCR, Gemini-based contextual interpretation, separate date analysis, and automated evaluation, the system successfully extracts the six required metadata fields.

The final test evaluation achieved **95.83% overall field-level recall across four test documents**, with one identified discrepancy between the model prediction and the supplied ground-truth end date.

In addition to dataset-based evaluation, the system supports individual custom document testing, allowing users to supply a new DOCX or scanned image and obtain structured metadata without requiring a dataset CSV entry.

The implementation provides a reproducible extraction pipeline that can be extended to support additional document formats and agreement types.
from pathlib import Path

from src.document_loader import extract_text_from_docx

train_folder = Path("data/train")
docx_files = list(train_folder.glob("*.docx"))

if not docx_files:
    print("No DOCX files found.")

else:
    test_file = docx_files[0]
    text = extract_text_from_docx(str(test_file))

    print(f"File: {test_file.name}")
    print(f"Extracted characters: {len(text)}")
    print("\n===== BEGINNING OF DOCUMENT =====\n")
    print(text[:500])

    print("\n===== END OF DOCUMENT =====\n")
    print(text[-500:])
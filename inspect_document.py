from src.document_loader import load_document

file_path = "data/train/36199312-Rental-Agreement.png"

text = load_document(file_path)

print(f"Document: {file_path}")
print(f"Total characters: {len(text)}")
print("=" * 80)
print(text)
print("=" * 80)
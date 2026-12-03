from pathlib import Path
from difflib import SequenceMatcher

from src.document_loader import load_document

train_folder = Path("data/train")

file_a = train_folder / (
    "6683127-House-Rental-Contract-GERALDINE-GALINATO-v2-Page-1.docx"
)

file_b = train_folder / (
    "6683129-House-Rental-Contract-Geraldine-Galinato-v2.docx"
)

text_a = load_document(str(file_a))
text_b = load_document(str(file_b))

similarity = SequenceMatcher(None, text_a, text_b).ratio()

print("=" * 60)
print("DUPLICATE DOCUMENT COMPARISON")
print("=" * 60)

print(f"\nDocument A length: {len(text_a)} characters")
print(f"Document B length: {len(text_b)} characters")

print(f"\nText similarity: {similarity:.2%}")

print("\nAre the extracted texts exactly identical?")
print(text_a == text_b)

print("\n" + "=" * 60)
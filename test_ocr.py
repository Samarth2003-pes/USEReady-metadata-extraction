from pathlib import Path
from PIL import Image
import pytesseract


# Tell Python where the Tesseract executable is located
pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Users\Admin\OneDrive\Desktop\tesseract.exe"
)

# Locate PNG documents
train_folder = Path("data/train")
png_files = list(train_folder.glob("*.png"))

if not png_files:
    print("No PNG files found.")

else:
    # Select the first PNG for testing
    image_path = png_files[0]

    # Open the image
    image = Image.open(image_path)

    # Perform OCR
    extracted_text = pytesseract.image_to_string(image)

    print(f"File: {image_path.name}")
    print(f"Extracted characters: {len(extracted_text)}")

    print("\n===== OCR OUTPUT =====\n")
    print(extracted_text[:2000])
    print("\n===== END OCR OUTPUT =====")
    
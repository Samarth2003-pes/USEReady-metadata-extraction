from pathlib import Path
from docx import Document
from PIL import Image
import os
import pytesseract


# Configure the Tesseract executable
# pytesseract.pytesseract.tesseract_cmd = (
#     r"C:\Users\Admin\OneDrive\Desktop\tesseract.exe"
# )
pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Users\Admin\OneDrive\Desktop\userready\tesseract.exe"
)

def extract_text_from_docx(file_path: str) -> str:
    """Extract text from a Word document, including tables."""

    document = Document(file_path)
    extracted_content = []

    for element in document.iter_inner_content():

        if hasattr(element, "text"):
            text = element.text.strip()

            if text:
                extracted_content.append(text)

        elif hasattr(element, "rows"):
            for row in element.rows:
                row_text = []

                for cell in row.cells:
                    cell_text = cell.text.strip()

                    if cell_text:
                        row_text.append(cell_text)

                if row_text:
                    extracted_content.append(" | ".join(row_text))

    return "\n".join(extracted_content)


def extract_text_from_png(file_path: str) -> str:
    """Extract text from a PNG image using OCR."""

    image = Image.open(file_path)

    extracted_text = pytesseract.image_to_string(image)

    return extracted_text.strip()


def load_document(file_path: str) -> str:
    """
    Automatically extract text based on the document's file type.
    """

    file_path = Path(file_path)
    extension = file_path.suffix.lower()

    if extension == ".docx":
        return extract_text_from_docx(str(file_path))

    elif extension == ".png":
        return extract_text_from_png(str(file_path))

    else:
        raise ValueError(f"Unsupported file type: {extension}")
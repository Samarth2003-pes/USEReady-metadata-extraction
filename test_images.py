from pathlib import Path
from PIL import Image


train_folder = Path("data/train")

png_files = list(train_folder.glob("*.png"))

if not png_files:
    print("No PNG files found.")

else:
    for file_path in png_files:

        image = Image.open(file_path)

        print(f"File: {file_path.name}")
        print(f"Image size: {image.size}")
        print(f"Image mode: {image.mode}")
        print("-" * 50)
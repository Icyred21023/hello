from pathlib import Path
from tkinter import Tk, filedialog
from PIL import Image, ImageChops

# ================= CONFIG =================

MASK_PATH = r"C:\Users\Chloroform\Desktop\MarvelBans\_Mastery_Sheet_Editor\circle_mask219.png"
OUTPUT_SIZE = (50, 50)
OUTPUT_FOLDER = "py edit"

# ==========================================


def main():
    root = Tk()
    root.withdraw()

    selected = filedialog.askdirectory(
        title="Select PNG source directory"
    )

    root.destroy()

    if not selected:
        return

    source_dir = Path(selected)
    output_dir = source_dir / OUTPUT_FOLDER
    output_dir.mkdir(exist_ok=True)

    mask = Image.open(MASK_PATH).convert("RGBA")
    mask_alpha = mask.getchannel("A")

    for file in source_dir.iterdir():

        if not file.is_file() or file.suffix.lower() != ".png":
            continue

        if file.resolve() == Path(MASK_PATH).resolve():
            continue

        try:
            with Image.open(file) as img:
                img = img.convert("RGBA")

                # Resize mask to match source image dimensions
                alpha = mask_alpha.resize(
                    img.size,
                    Image.Resampling.LANCZOS
                )

                # Apply clipping mask while preserving source transparency
                combined_alpha = ImageChops.multiply(
                    img.getchannel("A"),
                    alpha
                )

                img.putalpha(combined_alpha)

                # Resize final image
                img = img.resize(
                    OUTPUT_SIZE,
                    Image.Resampling.LANCZOS
                )

                # Save using original filename
                img.save(output_dir / file.name)

                print(f"Processed: {file.name}")

        except Exception as e:
            print(f"Failed: {file.name} - {e}")

    print(f"\nCompleted. Output directory: {output_dir}")


if __name__ == "__main__":
    main()
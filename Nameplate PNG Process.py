from pathlib import Path
from tkinter import Tk, filedialog
from PIL import Image, ImageChops

# ================= CONFIG =================

MASK_PATH = r"C:\Users\Chloroform\Desktop\MarvelBans\_Mastery_Sheet_Editor\circle_mask219.png"
OVERLAY_PATH = r"C:\Users\Chloroform\Desktop\MarvelBans\_Mastery_Sheet_Editor\circle_shadow.png"

OUTPUT_SIZE = (109, 109)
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

    mask_alpha = Image.open(MASK_PATH).convert("L")

    overlay = Image.open(OVERLAY_PATH).convert("RGBA")

    excluded_files = {
        Path(MASK_PATH).resolve(),
        Path(OVERLAY_PATH).resolve()
    }

    for file in source_dir.iterdir():

        if not file.is_file() or file.suffix.lower() != ".png":
            continue

        if file.resolve() in excluded_files:
            continue

        try:
            with Image.open(file) as img:
                img = img.convert("RGBA")

                # Resize mask to match source dimensions
                alpha = mask_alpha.resize(
                    img.size,
                    Image.Resampling.LANCZOS
                )

                # Apply clipping mask
                combined_alpha = ImageChops.multiply(
                    img.getchannel("A"),
                    alpha
                )

                img.putalpha(combined_alpha)

                # Resize overlay to match source dimensions
                overlay_resized = overlay.resize(
                    img.size,
                    Image.Resampling.LANCZOS
                )

                # Composite overlay above masked image
                img = Image.alpha_composite(
                    img,
                    overlay_resized
                )

                # Resize flattened image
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
"""Generate Windows (.ico) and macOS (.icns) icons from assets/paltabyte.png.

The Linux build can use the PNG directly, but Windows and macOS need their
own icon container formats. Run this once locally before building on those
platforms (GitHub Actions runs it automatically):

    pip install Pillow
    python tools/create_icons.py
"""
from __future__ import annotations

from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

SOURCE = ASSETS / "paltabyte.png"
WINDOWS_ICON = ASSETS / "paltaplanner.ico"
MAC_ICON = ASSETS / "paltaplanner.icns"


def create_square_image(image: Image.Image) -> Image.Image:
    """Center the logo on a transparent square canvas.

    Icon formats expect a square source image; a non-square PNG would
    otherwise be stretched instead of padded.
    """
    image = image.convert("RGBA")
    side = max(image.width, image.height)

    square = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    x = (side - image.width) // 2
    y = (side - image.height) // 2
    square.paste(image, (x, y), image)

    return square.resize((1024, 1024), Image.Resampling.LANCZOS)


def main() -> None:
    if not SOURCE.exists():
        raise FileNotFoundError(
            f"Logo not found: {SOURCE}\n"
            "Add assets/paltabyte.png to the project before running this script."
        )

    master = create_square_image(Image.open(SOURCE))

    master.save(
        WINDOWS_ICON,
        format="ICO",
        sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)],
    )
    master.save(MAC_ICON, format="ICNS")

    print(f"Creado: {WINDOWS_ICON}")
    print(f"Creado: {MAC_ICON}")


if __name__ == "__main__":
    main()

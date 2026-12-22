"""Repack the Las Vegas image sequences: python3 Tools/las_vegas_flipbooks.py /path/to/unpacked/mhk_4 (Pillow)."""

import argparse
from pathlib import Path

from PIL import Image, ImageOps

TEXTURES: Path = Path(__file__).resolve().parents[1] / "Packages/org.mhkose.mod.mhkt/Tracks/mhkt_las_vegas/Textures"

# LightWave ISEQ prefixes and frame ranges from leuchtelemente, fackelflammen and boden_main.
# Columns match the checked-in Texture2DArray import settings. TIME rates live on the materials.
SEQUENCES: tuple[tuple[str, str, range, int], ...] = (
    ("lampen_0004", "feld{:04d}", range(3000, 3020), 4),
    ("lampen_0006", "rund2_{:04d}", range(1, 21), 4),
    ("lampen_0008", "runda{:04d}", range(1, 17), 4),
    ("lampen_0010", "lampe_{:03d}", range(69), 3),
    ("lampen_0011", "lampe_{:03d}", range(8), 2),
    ("lampen_0017", "lampe_{:03d}", range(9), 3),
    ("fackelflamme_0002", "fackelflamme_{:03d}", range(32), 4),
    ("wasser_0001", "wasser_{:03d}", range(13), 2),
)


def pack(source: Path, name: str, pattern: str, frames: range, columns: int) -> None:
    library = "realistic" if name.startswith("lampen_") else "cartoon"
    folder = source / "X/VisLib" / library / "textures_animated" / name
    # Only the first frame is a BMP. The subsequent DDS files are upside down and
    # sometimes twice as wide. Keep that resolution and only scale the BMP to fit.
    with Image.open(folder / f"{pattern.format(frames[0])}.bmp") as image:
        first = image.convert("RGB")
    with Image.open(folder / f"{pattern.format(frames[1])}.bmp.dds") as image:
        width, height = image.size
    rows = (len(frames) + columns - 1) // columns
    sheet = Image.new("RGB", (columns * width, rows * height))
    size = (width, height)
    sheet.paste(first if first.size == size else first.resize(size, Image.Resampling.BILINEAR))
    for index, frame in enumerate(frames[1:], 1):
        path = folder / f"{pattern.format(frame)}.bmp.dds"
        with Image.open(path) as image:
            if image.size != size:
                raise ValueError(f"Unexpected frame size {image.size} in {path}")
            sheet.paste(ImageOps.flip(image), (index % columns * width, index // columns * height))
    sheet.save(TEXTURES / "Flipbooks" / f"{name}_{len(frames)}.png")
    # lampe_000.png belongs to the arrows (0017), not to either of the lamp strips.
    if name in ("lampen_0010", "lampen_0011"):
        first.save(TEXTURES / f"{name}_000.png")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Unpacked Thunder folder containing X/VisLib")
    args = parser.parse_args()
    (TEXTURES / "Flipbooks").mkdir(exist_ok=True)
    for sequence in SEQUENCES:
        pack(args.source, *sequence)


if __name__ == "__main__":
    main()

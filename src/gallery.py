"""Tile the nine actual exports in numeric order without scaling or cropping."""

import argparse
from pathlib import Path

from PIL import Image

FILENAME = "00 九宫格.jpg"
SIDE = 2160
GUTTER = 24


def gallery(folder: Path, dest: Path):
    files = [list(folder.glob(f"{i:02d} *.png")) for i in range(1, 10)]
    if any(len(paths) != 1 for paths in files):
        raise ValueError("Expected exactly one PNG per number 01–09 in the image folder")
    if dest.exists():
        raise FileExistsError(dest)
    size = SIDE * 3 + 4 * GUTTER
    sheet = Image.new("RGB", (size, size), "#f6f3ec")
    for i, (path,) in enumerate(files):
        row, col = divmod(i, 3)
        with Image.open(path) as tile:
            if tile.size != (SIDE, SIDE) or tile.convert("RGBA").getchannel("A").getextrema() != (
                255,
                255,
            ):
                raise ValueError(f"Expected an opaque 2160 square: {path}")
            sheet.paste(
                tile.convert("RGB"), (GUTTER + col * (SIDE + GUTTER), GUTTER + row * (SIDE + GUTTER))
            )
    sheet.save(dest, "JPEG", quality=96, subsampling=0, optimize=True, progressive=True)
    print(f"Gallery {size} × {size} → {dest}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image", type=Path)
    parser.add_argument("--dest", type=Path)
    args = parser.parse_args()
    gallery(args.image, args.dest or args.image / FILENAME)

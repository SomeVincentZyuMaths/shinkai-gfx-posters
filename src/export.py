"""Export the SVGs as exact viewer proofs. No painting, filters or sharpening."""
from argparse import ArgumentParser
from io import BytesIO
from pathlib import Path

from PIL import Image
from resvg_py import svg_to_bytes
from build import DEST, TITLES


def source(i: int) -> Path:
    if i == 0:
        return DEST / '00 九宫格.svg'
    return DEST / f'{i:02} {TITLES[i-1]}.svg'


def render(svg: Path, side: int) -> bytes:
    return svg_to_bytes(svg_path=str(svg), width=side, height=side, skip_system_fonts=True)


def convert(i: int) -> None:
    svg = source(i)
    side = 4096 if i else 6096
    data = render(svg, side)
    output = svg.with_suffix('.png' if i else '.jpg')
    with Image.open(BytesIO(data)) as image:
        if image.size != (side, side):
            raise ValueError(f'Wrong render size for {svg.name}')
        if 'A' in image.getbands() and image.getextrema()[-1] != (255,255):
            raise ValueError(f'Check the background of {svg.name} for transparency')
        if i:
            output.write_bytes(data)
        else:
            image.convert('RGB').save(output, 'JPEG', quality=96, subsampling=0)
    print(f'{output.name}   {side} × {side}', flush=True)


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('numbers', nargs='*', type=int, choices=range(10))
    args = parser.parse_args()
    for number in args.numbers or [*range(1,10),0]:
        convert(number)

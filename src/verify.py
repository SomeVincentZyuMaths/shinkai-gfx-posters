"""Check the offline vector gallery and its direct exports."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from io import BytesIO
import re
from xml.etree import ElementTree as ET

from PIL import Image
from build import panel, svg
from export import source, render

NS = '{http://www.w3.org/2000/svg}'
LAYER = '{http://www.inkscape.org/namespaces/inkscape}groupmode'
TAGS = {'svg','title','g','defs','path','rect','ellipse','clipPath','linearGradient',
        'radialGradient','stop','pattern'}


def check(condition, detail):
    if not condition:
        raise ValueError(detail)


def inspect_svg(i):
    f = source(i)
    data = f.read_text(encoding='utf8')
    root = ET.fromstring(data)
    side, viewbox = (4096, 1000) if i else (12192, 3048)
    check(root.tag == NS+'svg', f.name)
    check(root.get('viewBox') == f'0 0 {viewbox} {viewbox}', f.name)
    check(root.get('width') == root.get('height') == str(side), f.name)
    check(all(e.tag in {NS+t for t in TAGS} for e in root.iter()), 'Unexpected SVG element')
    check(not re.search(r'href\s*=|data:|<!DOCTYPE|@import|<\?xml-stylesheet', data, re.I), f.name)
    ids = [e.get('id') for e in root.iter() if 'id' in e.attrib]
    check(len(set(ids)) == len(ids), 'Duplicate ID in '+f.name)
    refs = re.findall(r'url\(([^)]+)\)', data)
    check(set(refs) <= {'#'+s for s in ids}, 'Missing or external paint reference in '+f.name)
    counts = Counter(e.tag for e in root.iter())
    layers = [e for e in root if e.get(LAYER) == 'layer']
    if i:
        check(len(layers) >= 5, 'Missing editable groups')
        check(data == svg(f.stem, panel(i)), 'SVG and source have diverged in '+f.name)
    else:
        check(len(layers) == 9, 'Nine panels expected')
        for number, group in enumerate(layers, 1):
            x, y = (number-1)%3*1012+12, (number-1)//3*1012+12
            check(group.get('transform') == f'translate({x} {y})', 'Wrong sheet position')
            check(panel(number) in data, f'Stale tile {number}')
    return len(layers), counts[NS+'path']


def inspect_proof(i, full):
    path = source(i)
    f = path.with_suffix('.png' if i else '.jpg')
    side = 4096 if i else 6096
    with Image.open(f) as image:
        check(image.size == (side,side), f.name)
        check(image.format == ('PNG' if i else 'JPEG'), f.name)
        stats = image.getextrema()
        if 'A' in image.getbands():
            check(stats[-1] == (255,255), 'Transparent pixels in '+f.name)
        check(all(high-low > 85 for low,high in stats[:3]), 'Unexpected tonal range')
    if full:
        raw = render(path,side)
        if not i:
            stream = BytesIO()
            with Image.open(BytesIO(raw)) as sheet:
                sheet.convert('RGB').save(stream,'JPEG',quality=96,subsampling=0)
            raw = stream.getvalue()
        check(sha256(raw).digest() == sha256(f.read_bytes()).digest(), 'Stale proof '+f.name)


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--render', action='store_true', help='Render the SVGs again and compare exported bytes')
    args = parser.parse_args()
    total = 0
    for i in [*range(1,10),0]:
        layers, paths = inspect_svg(i)
        inspect_proof(i,args.render)
        if i:
            total += paths
        else:
            check(paths == total, 'Sheet path count')
        print(f'{source(i).stem}   {layers} layers, {paths} paths   OK', flush=True)

"""Trace only V1 scenery and the small figures in the three landscapes."""
import subprocess, sys
from pathlib import Path
import vtracer
from PIL import Image
from press import ROOT, PLATES

def trace(i):
    directory=ROOT.parent/'v1'/'assets'/'psd'
    candidates=sorted(directory.glob(f'{i:02}[ -]*.psd'))
    if len(candidates)!=1:
        raise ValueError(f'Expected one PSD starting with {i:02} in {directory}, found {len(candidates)}')
    psd=candidates[0]
    buf=subprocess.check_output(['node',Path(__file__).with_name('read-plate.cjs'),psd])
    width=1110 if i in [2,5,8] else 820
    plate=Image.frombytes('RGBA',(1800,1800),buf).resize((width,width),Image.Resampling.LANCZOS)
    scenic=i in [2,4,5,8]
    if scenic:
        plate=plate.convert('RGB').quantize(colors=100,dither=Image.Dither.NONE).convert('RGBA')
    cfg=vtracer.Config(filter_speckle=4 if i in [1,3,5,8] else 5,color_precision=6 if scenic else 5,layer_difference=12 if scenic else 19,
                       mode='spline',corner_threshold=54,length_threshold=4,path_precision=1)
    result=vtracer.convert_pixels(plate.tobytes(),width,width,cfg)
    if '<path' not in result: raise ValueError('No paths were found')
    PLATES.mkdir(exist_ok=True,parents=True)
    (PLATES/f'{i:02}.svg').write_text(result,encoding='utf8',newline='\n')
    print(i,result.count('<path'),len(result),flush=True)

if __name__=='__main__':
    for i in ([int(a) for a in sys.argv[1:]] or range(1,10)): trace(i)

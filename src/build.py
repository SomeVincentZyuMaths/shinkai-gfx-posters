"""Build editable SVG files and a self-contained nine-panel contact sheet."""
import json

from argparse import ArgumentParser
from press import ROOT,common,DEFS,wrap,g,r,LETTERS,LETTER_FILE,FONTS

TITLES=['你的名字 · 立花泷','你的名字 · 黄昏之时','你的名字 · 宫水三叶',
        '天气之子 · 天野阳菜','天气之子 · 云间放晴','天气之子 · 森岛帆高',
        '铃芽户缔 · 岩户铃芽','铃芽户缔 · 常世之门','铃芽户缔 · 宗像草太']
DEST=ROOT/'image'

def svg(title,content,side=4096,box=1000):
    return wrap('svg',{'xmlns':'http://www.w3.org/2000/svg','xmlns:inkscape':'http://www.inkscape.org/namespaces/inkscape',
        'width':side,'height':side,'viewBox':f'0 0 {box} {box}','stroke-linecap':'round','stroke-linejoin':'round'},
        '<title>'+title+'</title>\n'+content)

def panel(i):
    common()
    if i in (1,3):
        from thread import portrait
        content=portrait(i)
    elif i in (4,6):
        from rain import portrait
        content=portrait(i)
    elif i in (7,9):
        from keys import portrait
        content=portrait(i)
    else:
        from horizons import landscape
        content=landscape(i)
    body='<defs>\n'+''.join(DEFS)+'</defs>\n'+content
    prefix=f'p{i}-'
    return body.replace('id="','id="'+prefix).replace('url(#','url(#'+prefix)

def main():
    DEST.mkdir(parents=True,exist_ok=True)
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('numbers',nargs='*',type=int,choices=range(1,10))
    parser.add_argument('--lettering',action='store_true',help='Regenerate the bundled lettering from POSTER_FONTS')
    args = parser.parse_args()
    nums = sorted(set(args.numbers)) or list(range(1,10))
    if args.lettering:
        if len(nums)!=9: parser.error('Rebuild lettering for all nine panels together')
        if not FONTS.is_dir(): parser.error('Set POSTER_FONTS to a directory containing the five TTF files')
        LETTERS.clear()
    tiles=[r(0,0,3048,3048,'#fff9e9'),'<defs><clipPath id="square"><rect width="1000" height="1000"/></clipPath></defs>']
    for i in nums:
        name=f'{i:02} '+TITLES[i-1]
        body=panel(i)
        (DEST/(name+'.svg')).write_text(svg(name,body),encoding='utf8',newline='\n')
        x,y=(i-1)%3*1012+12,(i-1)//3*1012+12
        tiles.append(g(body,f'translate({x} {y})',clip='square',label=name))
        print(name)
    if args.lettering:
        LETTER_FILE.parent.mkdir(parents=True,exist_ok=True)
        LETTER_FILE.write_text(json.dumps(LETTERS,ensure_ascii=False,indent=2)+'\n',encoding='utf8',newline='\n')
    if nums==list(range(1,10)):
        (DEST/'00 九宫格.svg').write_text(svg('三部电影 · 九张矢量海报',''.join(tiles),12192,3048),encoding='utf8',newline='\n')

if __name__=='__main__':main()

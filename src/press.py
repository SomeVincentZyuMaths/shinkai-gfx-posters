"""Drawing primitives in 1000-unit sheets. The output is standalone SVG."""
from pathlib import Path
from math import sin, cos, pi, hypot
import random
from functools import lru_cache
import json
import os

ROOT = Path(__file__).resolve().parents[1]
FONTS = Path(os.environ.get("POSTER_FONTS", ROOT / "fonts"))
LETTER_FILE = ROOT / "plates" / "lettering.json"
LETTERS = json.loads(LETTER_FILE.read_text(encoding='utf8')) if LETTER_FILE.is_file() else {}
DEFS = []
WHITE = '#fff7dc'
INK = '#251e36'
DARK = '#0b1231'

def n(x):
    return str(round(float(x), 3)).removesuffix('.0')

def color(s):
    if not s: return 'none'
    if s.startswith('@'): return 'url(#'+s[1:]+')'
    return s

def wrap(tag, props, content=None):
    attrs = ''.join(' '+k+'="'+str(v)+'"' for k,v in props.items() if v is not None)
    return ('<'+tag+attrs+'/>' if content is None else '<'+tag+attrs+'>'+content+'</'+tag+'>')+'\n'

def paint(c, s=None, w=1, o=1):
    a={'fill':color(c)}
    if s: a.update({'stroke':color(s), 'stroke-width':n(w)})
    if o!=1: a['opacity']=n(o)
    return a

def p(d,c,s=None,w=1,o=1):
    return wrap('path',{'d':d, **paint(c,s,w,o)})
def l(d,c,w=1,o=1): return p(d,None,c,w,o)

def e(x,y,rx,ry,c,o=1,a=0):
    return wrap('ellipse',{'cx':n(x),'cy':n(y),'rx':n(rx),'ry':n(ry), **paint(c,o=o),
        'transform':f'rotate({n(a)} {n(x)} {n(y)})' if a else None})

def r(x,y,w,h,c,o=1):
    return wrap('rect',{'x':n(x),'y':n(y),'width':n(w),'height':n(h),**paint(c,o=o)})
def bg(c): return r(0,0,1000,1000,c)

def g(items,tr=None,o=1,label=None,clip=None):
    props={'transform':tr,'opacity':n(o) if o!=1 else None,
           'clip-path':'url(#'+clip+')' if clip else None}
    if label: props.update({'inkscape:label':label,'inkscape:groupmode':'layer'})
    return wrap('g',props,items if isinstance(items,str) else ''.join(items))
def layer(label,items): return g(items,label=label)
def move(content,x,y,scale=1,angle=0):
    return g(content,f'translate({n(x)} {n(y)}) rotate({n(angle)}) scale({n(scale)})')
def grad(name,values,axis=(0,0,0,1)):
    pts=[]
    for i,v in enumerate(values):
        if type(v)==str:v=(i/(len(values)-1),v)
        pts.append(wrap('stop',{'offset':n(v[0]),'stop-color':v[1],
                    'stop-opacity':n(v[2]) if len(v)>2 else None}))
    if axis is not None:
        d={k:n(v) for k,v in zip(('x1','y1','x2','y2'),axis)}
        DEFS.append(wrap('linearGradient',{'id':name,**d},''.join(pts)))
    else:
        DEFS.append(wrap('radialGradient',{'id':name},''.join(pts)))
    return '@'+name

PLATES = Path(os.environ.get("POSTER_PLATES", ROOT / "plates"))

def plate(i, mapping=None):
    import re
    data=(PLATES/f'{i:02}.svg').read_text(encoding='utf8')
    width=float(re.search('width="([0-9.]+)',data)[1])
    body=data[data.index('<path'):data.rindex('</svg>')]
    for old,new in (mapping or {}).items(): body=body.replace('fill="'+old+'"','fill="'+color(new)+'"')
    if '<image' in body or 'data:' in body: raise ValueError('Expected paths only')
    return g(body,f'scale({1000/width:.10f})')

def clip(name,d,content):
    DEFS.append(wrap('clipPath',{'id':name},p(d,'#fff')))
    return g(content,clip=name)

def common():
    DEFS.clear()
    for k,c in [('ivory','#fff5bf'),('blue','#77e6ff'),('rose','#ff6b74'),('sun','#ff9e43'),
                ('blush','#ff7561'),('violet','#927dfa'),('milk','#fffdf1')]:
        grad(k,[(0,c,1),(.36,c,.55),(.72,c,.16),(1,c,0)],None)
    grad('amberEye',[(0,'#21182e'),(.46,'#58273b'),(.82,'#cb5834'),(1,'#ffcd66')])
    grad('seaEye',['#11132e','#28436d','#23b7cc'])
    grad('gilt',['#fff9c8','#dc8445','#fff9ad','#f4aa42'],(.1,.1,.83,.79))

def sparkle(x,y,z,c=WHITE,a=0):
    return move(p('M0 -1 Q.055 -.09 .18 -.068 L.74 0 Q.108 .06 .086 .13 L0 1 Q-.07 .1 -.16 .077 L-.73 0 Q-.11 -.056 -.08 -.16Z',c),x,y,z,a)

def stars(seed,count,h=1000,y0=0,w=1000,x0=0,c=WHITE):
    R=random.Random(seed)
    out=[]
    for i in range(count):
        x=R.uniform(x0,x0+w); y=R.uniform(y0,y0+h); s=.4+R.random()**6*1.6
        if i%39==3: out.extend([e(x,y,16,16,'@ivory',.23),sparkle(x,y,R.uniform(3.4,8),c,12)])
        else: out.append(e(x,y,s,s,c,R.uniform(.3,.97)))
    return ''.join(out)

def ring(cx,cy,rx,ry,c=WHITE,w=1,o=1,a=0):
    return wrap('ellipse',{'cx':n(cx),'cy':n(cy),'rx':n(rx),'ry':n(ry),
                'transform':f'rotate({n(a)} {n(cx)} {n(cy)})',**paint(None,c,w,o)})

def iris(cx,cy,rx,ry,rot=0,kind='amberEye'):
    warm=kind=='amberEye'
    lite='#ffcb62' if warm else '#8af4ed'
    mid='#ff9052' if warm else '#2db5cd' if kind=='seaEye' else '#77aabc'
    return g([
        e(0,0,19,28,'#21162e'),
        e(0,1,16.6,24,'@'+kind),
        e(0,-5,9.4,18,'#170f28'),
        p('M-13 11 Q-2 24 14 9 Q10 23 0 24 Q-10 23 -13 11Z',lite,o=.56),
        l('M-10 14 L-12 16 M-5 18 L-6 21 M2 18 L2 20 M8 14 L10 18',mid,1.7),
        e(-5,-10,7,11.5,'#fffef9',1,22),e(9,8,3.1,3.1,'#fffdd8'),
        e(-6.3,12,1.8,2,lite),e(9,-15,2.9,1.9,'#9cd7fe',.8),
        e(0,20,3,1,WHITE,.82)
    ],f'translate({cx} {cy}) rotate({rot}) scale({n(rx/19)} {n(ry/28)})')

def blush(x,y,w,h,a=0,opacity=.44):
    return g(e(0,0,w,h,'@blush',opacity)+''.join(l(f'M{i} -4 l-4 9','#d25551',1,.42)
               for i in range(-15,17,7)), f'translate({x} {y}) rotate({a})')

def strand(d,c,w,o=1): return l(d,c,w,o)
def lines(ds,c,w=1,o=1): return ''.join(l(d,c,w,o) for d in ds)
def paths(ds,c,o=1): return ''.join(p(d,c,o=o) for d in ds)

@lru_cache(None)
def font_data(face,weight):
    from fontTools.ttLib import TTFont
    import uharfbuzz as hb
    data=(FONTS/(face+'.ttf')).read_bytes()
    hbfont=hb.Font(hb.Face(data))
    tt=TTFont(FONTS/(face+'.ttf'))
    loc={}
    if 'fvar' in tt and weight:
        loc={'wght':weight}
        if face=='bod': loc['opsz']=82
        hbfont.set_variations(loc)
    return tt,tt.getGlyphSet(location=loc),hbfont

@lru_cache(None)
def outlined(value,face,weight,tracking,vertical):
    key = json.dumps([value,face,weight,tracking,vertical], ensure_ascii=False)
    if key in LETTERS and not os.environ.get('POSTER_FONTS'):
        return LETTERS[key]
    from fontTools.pens.svgPathPen import SVGPathPen
    from fontTools.pens.boundsPen import BoundsPen
    from fontTools.pens.transformPen import TransformPen
    import uharfbuzz as hb
    tt,gs,font=font_data(face,weight)
    buf=hb.Buffer(); buf.add_str(value); buf.guess_segment_properties()
    hb.shape(font,buf,{'kern':True})
    pen=SVGPathPen(gs,ntos=n); box=BoundsPen(gs)
    cursor=0
    for info,pos in zip(buf.glyph_infos,buf.glyph_positions):
        if info.codepoint==0: raise ValueError('Font misses a glyph in '+value)
        glyph=gs[tt.getGlyphName(info.codepoint)]
        x=(0 if vertical else cursor)+pos.x_offset
        y=(cursor if vertical else 0)-pos.y_offset
        for dst in [pen,box]:
            glyph.draw(TransformPen(dst,(1,0,0,-1,x,y)))
        cursor+=(font.face.upem if vertical else pos.x_advance)+font.face.upem*tracking
    LETTERS[key] = [pen.getCommands(),box.bounds]
    return LETTERS[key]

def typepath(value,face,w,x,y,c,angle=0,weight=0,track=0,vertical=False):
    d,(x1,y1,x2,y2)=outlined(value,face,weight,track,vertical)
    sc=w/(x2-x1)
    return g(p(d,c),f'translate({n(x)} {n(y)}) rotate({angle}) scale({sc:.8f}) translate({n(-(x1+x2)/2)} {n(-(y1+y2)/2)})')

def title(value,w,x,y,c=WHITE,angle=0,track=.19):
    return typepath(value,'ship',w,x,y,c,angle,track=track)

def paper_pattern(name,c,spacing=6,radius=1):
    DEFS.append(wrap('pattern',{'id':name,'width':spacing,'height':spacing,
        'patternUnits':'userSpaceOnUse','patternTransform':'rotate(26)'},e(spacing/2,spacing/2,radius,radius,c)))
    return '@'+name

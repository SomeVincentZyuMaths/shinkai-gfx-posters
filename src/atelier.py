"""Layer components for nine square posters. Coordinates are in a 1000 unit artboard."""
from pathlib import Path
import aggdraw as ag
from PIL import Image as Im,ImageDraw as ID,ImageFont as IF,ImageOps as IO,ImageFilter as FL,ImageColor,ImageChops as IC,ImageEnhance as IE
import numpy as np
import random,sys,math,json,os,re
from math import sin,cos,pi,sqrt,exp
S=int(os.environ.get('POSTERSIZE','1800'))
K=S/1000
B=(S,S)
X=(np.arange(S,dtype='float32')+.5)[None,:]/K
Y=X.T
LZ=Im.Resampling.LANCZOS
RGB=lambda c:ImageColor.getrgb(c) if isinstance(c,str) else c
E=lambda x:round(x*K)
def empty(): return Im.new('RGBA',B)
def bw(a):
    if isinstance(a,Im.Image):return a.convert('L')
    return Im.fromarray(np.uint8(np.clip(np.broadcast_to(a,B)*255+.5,0,255)))
def arr(a):return np.asarray(a,dtype='float32')/255
def smooth(a,b,t):
    v=np.clip((t-a)/(b-a),0.,1.)
    return v*v*(3-2*v)
def solid(c):return Im.new('RGB',B,c)
def interp(v,stops):
    keys=np.asarray([x for x,c in stops])
    vs=np.asarray([RGB(c) for x,c in stops])
    q=np.asarray(np.clip(v,keys[0],keys[-1]),dtype='float32')
    return Im.fromarray(np.stack([np.uint8(np.interp(q,keys,cs)+.5) for cs in vs.T],axis=-1))
def sky(stops,slant=0):
    if slant:return interp((Y+slant*(X-500))/1000,stops)
    return interp(Y/1000,stops).resize(B)
def grade(im,colors,mix=1,lo=0,hi=255,contrast=1,sharp=0):
    im=im.convert('RGB')
    if contrast!=1:im=IE.Contrast(im).enhance(contrast)
    if colors:
        t=np.linspace(0,1,len(colors))
        d=np.array([RGB(c) for c in colors])
        lut=np.stack([np.uint8(np.interp((np.arange(256)-lo)/(hi-lo),t,ch)+.5) for ch in d.T],-1)
        tinted=Im.fromarray(lut[np.asarray(im.convert('L'))])
        im=Im.blend(im,tinted,mix)
    if sharp: im=im.filter(FL.UnsharpMask(1.8*K,sharp,4))
    return im
def read(f):
    with Im.open(f) as im:return im.convert('RGB')
def place(im,width,x,y,rot=0):
    im=im.resize((E(width),round(E(width)*im.height/im.width)),LZ)
    if rot:im=im.rotate(rot,Im.Resampling.BICUBIC,expand=True)
    a=Im.new(im.mode,B,0);a.paste(im,(E(x),E(y)));return a
def fit(f,width,x,y,box=None):
    im=read(f)
    if box: im=im.crop(box)
    return place(im,width,x,y)
def path(p,col,w=0,sz=B,scale=K,opacity=255):
    im=Im.new('RGBA',sz);d=ag.Draw(im);d.settransform((scale,0,0,0,scale,0))
    if w:d.symbol((0,0),ag.Symbol(p),ag.Pen(RGB(col),w,opacity))
    else:d.symbol((0,0),ag.Symbol(p),ag.Brush(RGB(col),opacity))
    d.flush();return im
def contour(p,width,x=0,y=0,source_width=1000,feather=.45):
    mask=Im.new('L',B,0);d=ag.Draw(mask)
    a=K*width/source_width;d.settransform((a,0,x*K,0,a,y*K));d.symbol((0,0),ag.Symbol(p),ag.Brush(255));d.flush()
    return mask.filter(FL.GaussianBlur(feather*K)) if feather else mask
def line(im,p,col,w):
    d=ag.Draw(im);d.settransform((K,0,0,0,K,0))
    d.symbol((0,0),ag.Symbol(p),ag.Pen(RGB(col),w));d.flush()
def edge(m,thick):
    f=2*max(1,E(abs(thick)))+1
    return m.filter(FL.MaxFilter(f) if thick>0 else FL.MinFilter(f))
def ringmask(m,t):return IC.subtract(edge(m,t),m)
def glow(x,y,rx,ry=None,th=0):
    ry=ry or rx
    c,s=cos(th),sin(th)
    u=X-x;v=Y-y
    return np.exp(-.5*((u*c+v*s)**2/(rx*rx)+(v*c-u*s)**2/(ry*ry)))
def halo(cx,cy,r,w,stretch=1):
    return np.exp(-((np.hypot((X-cx), (Y-cy)/stretch)-r)/w)**2)
def paper(seed=8):
    a=np.random.default_rng(seed)
    def tex(f,s):
        return arr(Im.fromarray(np.uint8(np.clip(a.normal(128,s,(S//f,S//f)),0,255))).resize(B,Im.Resampling.BILINEAR))-.5
    return bw(.50+tex(1,28)+tex(3,11)+tex(18,4)+tex(7,5)).convert('RGB')
def dots(im,pitch=5,angle=.47,maxsize=.47):
    u=(X*cos(angle)+Y*sin(angle))/pitch;v=(X*sin(angle)-Y*cos(angle))/pitch
    k=1-arr(im.convert('L').filter(FL.GaussianBlur(pitch*K*.33)))
    return np.clip(.5+(maxsize*np.sqrt(k)-np.hypot(u-np.round(u),v-np.round(v)))*pitch*K,0,1)
def star(d,x,y,r,col,aspect=1.65):
    p=[]
    for k in range(8):
        a=k*pi/4;v=.185 if k%2 else 1
        p.append((E(x+r*cos(a)*v),E(y+r*sin(a)*v*aspect)))
    d.polygon(p,fill=col)
def dust(seed,n,area=(0,0,1000,1000),flare=0,c='#fff7d4',maxr=2):
    a=empty();d=ID.Draw(a);rd=random.Random(seed)
    for i in range(n):
        x=rd.uniform(area[0],area[2]);y=rd.uniform(area[1],area[3])
        r=.25+maxr*rd.random()**5
        col=(*RGB(c),rd.randrange(45,245))
        if rd.random()<flare:star(d,x,y,r*4+1,col)
        else:d.ellipse((E(x-r),E(y-r),E(x+r),E(y+r)),fill=col)
    return a
def orbit(cx,cy,rx,ry,rot=0,ink='#fff7d2',w=1,portion=(0,2*pi),stars=()):
    paper=empty();d=ID.Draw(paper)
    def pos(a):
        u=rx*cos(a);v=ry*sin(a)
        return cx+u*cos(rot)-v*sin(rot),cy+u*sin(rot)+v*cos(rot)
    pts=[pos(x) for x in np.linspace(*portion,1200)]
    line(paper,'M '+' L '.join('%.2f %.2f'%p for p in pts),ink,w)
    for angle,r in stars: star(d,*pos(angle),r,ink)
    return paper
def fontface(font,s,weight=None):
    ft=IF.truetype(font+'.ttf',int(s))
    if weight:
        ft.set_variation_by_axes([weight,82] if font=='bod' else [weight])
    return ft
def label(value,face,width,center,ink,angle=0,weight=None,tracking=0,vertical=False):
    sz=400;f=fontface(face,sz,weight)
    if vertical:
        q=Im.new('L',(sz*2,int(sz*(len(value)*(1+tracking)+1))),0);d=ID.Draw(q)
        for k,ch in enumerate(value):
            d.text((sz,sz*(1+k*(1+tracking))),ch,font=f,anchor='mm',fill=255)
    else:
        q=Im.new('L',(int(f.getlength(value)+sz*(2+len(value)*max(tracking,0))),sz*3),0)
        d=ID.Draw(q)
        if tracking:
            x=sz
            for ch in value:
                d.text((x,sz*1.7),ch,font=f,anchor='ls',fill=255);x+=f.getlength(ch)+sz*tracking
        else:d.text((sz,sz*1.7),value,font=f,anchor='ls',fill=255)
    q=q.crop(q.getbbox())
    q=q.resize((E(width),max(1,round(q.height*E(width)/q.width))),LZ)
    if angle:q=q.rotate(angle,Im.Resampling.BICUBIC,expand=True)
    a=Im.new('L',B);a.paste(q,(E(center[0])-q.width//2,E(center[1])-q.height//2))
    im=Im.new('RGBA',B,ink);im.putalpha(a);return im
class Poster:
    def __init__(self,number,title):
        self.n=number
        self.dir=Path(os.getenv('LAYERROOT','layers'))/('%02d'%number)
        self.dir.mkdir(parents=True,exist_ok=True)
        self.plan={'width':S,'title':title,'layers':[]}
        self.g='底版'
    def group(self,name):self.g=name
    def add(self,name,im,opacity=1,mode='normal',mask=None,smart=False,hidden=False):
        if isinstance(im,str):im=solid(im)
        im=im.convert('RGBA')
        assert im.size==B,(name,im.size)
        if mask is not None:mask=bw(mask)
        box=(0,0,S,S) if smart or mask else im.getbbox()
        if not box: raise RuntimeError(name)
        e={'name':name,'group':self.g,'opacity':opacity,'blendMode':mode,'left':box[0],'top':box[1],'hidden':hidden,'smart':smart}
        e['image']='%02d.png'%len(self.plan['layers'])
        im.crop(box).save(self.dir/e['image'],compress_level=1)
        if mask is not None:
            e['mask']='m'+e['image']
            mask.save(self.dir/e['mask'],compress_level=1)
        self.plan['layers'].append(e)
    def light(self,name,color,fields,opacity=1,mode='screen'):
        im=Im.new('RGBA',B,color)
        q=fields if not isinstance(fields,(tuple,list)) else sum(glow(*v) for v in fields)
        im.putalpha(bw(q));self.add(name,im,opacity,mode)
    def letters(self,name,im,glowc=None,opacity=.54):
        if glowc:
            q=Im.new('RGBA',B,glowc)
            q.putalpha(im.getchannel('A').filter(FL.GaussianBlur(5*K)))
            self.add(name+' · 光晕',q,opacity,'screen' if glowc!='#060e2c' else 'multiply')
        self.add(name,im)
    def finish(self,grain=.43):
        self.group('06  纸面与颗粒')
        self.add('细颗粒 · 中性灰',paper(451+self.n),grain,'overlay')
        (self.dir/'layout.json').write_text(json.dumps(self.plan,ensure_ascii=False,indent=2),encoding='utf8')
        print(self.n,self.plan['title'],len(self.plan['layers']),flush=True)
def ribbon(ps,p,c='#e62035',thickness=7,name='组纽'):
    a=path(p,'#570e2b',thickness+1.8)
    a.alpha_composite(path(p,c,thickness))
    a.alpha_composite(path(p,'#ffb875',thickness*.16))
    a.alpha_composite(path(p,'#f43d42',max(.45,thickness*.07)))
    ps.add(name,a)
def astral(ps,cx,cy,r,color='#fff7d4',ang=0):
    im=empty()
    d=ID.Draw(im)
    star(d,cx,cy,r,color,1.56)
    ps.light('衍射光',color,[(cx,cy,r*.8,r*.8),(cx,cy,r*3.1,r*.045,ang)],.78)
    ps.add('星芒',im)

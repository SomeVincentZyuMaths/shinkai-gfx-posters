from atelier import *
from yourname import starfield
SUZU="""M158 422 Q188 365 222 341 L240 340 Q252 325 306 333 L321 301 329 301 328 270 Q306 247 304 225 Q298 231 291 222 L274 197 Q267 180 275 153 Q269 137 277 84 L303 24 335 -6 465 -9 Q525 37 519 94 Q586 82 593 116 Q635 116 654 166 Q632 123 607 123 Q574 126 535 137 Q559 138 588 167 Q611 185 629 169 Q621 189 601 185 Q635 216 618 238 Q653 252 676 217 Q672 275 576 255 L587 275 Q574 259 537 253 Q529 310 500 276 Q523 292 534 254 Q507 249 488 231 L474 243 466 245 435 280 431 305 442 307 458 339 Q480 324 524 343 Q584 347 607 412 Z"""
SOUTA="""M93 391 Q99 352 115 338 L150 323 L163 305 Q193 300 225 285 L134 280 113 273 Q79 268 76 237 Q92 248 142 237 L158 234 129 202 Q81 172 50 208 Q41 177 81 157 Q110 137 151 157 C118 123 73 131 41 166 Q49 105 156 152 L134 122 Q99 89 84 95 Q97 73 148 127 Q176 172 224 138 Q232 119 231 113 L221 99 222 111 Q203 93 201 60 Q194 72 198 102 Q184 84 194 28 Q178 44 171 62 Q172 36 205 4 Q169 17 162 42 Q174 9 201 -5 L440 -9 Q463 25 466 76 Q466 131 489 182 Q515 250 476 277 Q521 282 541 309 L543 322 615 365 641 411 Z"""
DOOR="""M56 897 L78 219 111 186 137 76 159 77 158 196 462 196 469 472 524 516 469 487 473 612 505 675 474 699 506 772 478 805 476 893 349 908 319 915 265 917 240 932 246 904 124 896 94 913 Z"""
CHALK='#fff0cf'
INK='#122034'
def flurry(P,seed,c,amount=36,hero=0,area=(0,0,1000,1000)):
    rd=random.Random(seed)
    sheets=[empty(),empty()]
    for j in range(amount):
        x=rd.uniform(area[0],area[2]);y=rd.uniform(area[1],area[3])
        if hero and (x-hero[0])**2/hero[2]**2+(y-hero[1])**2/hero[3]**2<1:continue
        r=rd.uniform(4,34)
        t=rd.uniform(-1.2,.65);c0=cos(t);s=sin(t)
        def pt(u,v): return '%.2f %.2f'%(x+(u*c0-v*s)*r,y+(u*s+v*c0)*r)
        col=rd.choice(c)
        l=path('M'+pt(-1,0)+' Q'+pt(.05,-.73)+' '+pt(1,0)+' Q'+pt(-.25,.1)+' '+pt(-1,0)+' Z',col)
        l.alpha_composite(path('M'+pt(-1,0)+' Q'+pt(.44,.44)+' '+pt(1,0)+' Q'+pt(0,-.21)+' '+pt(-1,0)+' Z',rd.choice(c)))
        sheets[1 if r>26 else 0].alpha_composite(l)
    P.add('风 · 碎叶',sheets[0],.93)
    P.add('近景 · 散焦',sheets[1].filter(FL.GaussianBlur(1.7*K)),.76)
def key(P,cx,cy,deg,size):
    a=empty()
    col='#ffcd67'
    def point(x,y):
        u=deg*pi/180
        return (cx+(cos(u)*x-sin(u)*y)*size,cy+(sin(u)*x+cos(u)*y)*size)
    def stroke(points,c,w):
        line(a,'M '+' L '.join('%.2f %.2f'%point(x,y) for x,y in points),c,w*size)
    def loop(x,y,r,c,w):
        stroke([(x+cos(i*pi/60)*r,y+sin(i*pi/60)*r) for i in range(121)],c,w)
    for c,w in [('#462431',11.6),('#d58232',10),('#fdea8d',6.2)]:
        stroke([(0,24),(0,184),(25,184),(25,168),(12,168)],c,w)
        stroke([(0,145),(20,145)],c,w)
        loop(0,0,27,c,w)
        loop(0,-34,11,c,w*.64)
        stroke([(-13,42),(13,42)],c,w*.68)
        stroke([(-9,51),(9,51)],c,w*.67)
    P.add('钥匙 · 黄铜',a)
    astral(P,*point(-18,-17),5,'#fff0bb')
def make(n):
    if n==8:return portal()
    girl=n==7
    P=Poster(n,'07 铃芽户缔 · 岩户铃芽' if girl else '09 铃芽户缔 · 宗像草太')
    P.group('01  印刷底色')
    if girl:
        W,x,y=1320,-90,-2
        cel=fit('s4.jpg',W,x,y); m=contour(SUZU,W,x,y,680)
        # Windows between the moving strands of hair.
        for hole in ['M 521 102 Q574 94 588 115 Q550 118 521 107 Z','M 549 182 Q628 195 611 235 Q588 234 549 182 Z']:
            m=IC.subtract(m,contour(hole,W,x,y,680))
        c1='#f1e0bb';c2='#ed3c27';fg='#121b31';ink=INK
        cx,cy=583,342
        b=grade(fit('s3.jpg',1300,-140,-221),['#553643','#ca5437','#f07844','#ffcd6d','#fff3d1'],.96,14,235,1.07)
        art=grade(cel,['#0c1b2e','#3c2530','#ce543a','#f9ba74','#ffefd1'],.56,40,239,1.14,44)
        old='铃芽 · 风起'
    else:
        W,x,y=1360,-264,-6
        cel=fit('s5.jpg',W,x,y);m=contour(SOUTA,W,x,y,680)
        m=IC.subtract(m,contour('M 138 206 Q187 235 210 228 Q211 244 138 206 Z',W,x,y,680))
        c1='#091b27';c2='#00a6a4';fg='#fff1cc';ink='#09162d'
        cx,cy=388,340
        b=grade(fit('s3.jpg',1300,-43,-270),['#0a0f1e','#07223b','#0d484b','#1c917b','#aff8c1'],.95,15,242,1.1)
        art=grade(cel,['#070d19','#102539','#276569','#a39272','#ebcf8d','#fff0c9'],.62,21,160,1.08,41)
        old='草太 · 回望'
    P.add('色纸',c1)
    P.add('废墟 · 分色',b,.50 if girl else .81,'multiply' if girl else 'normal',smart=True)
    P.add('圆版 · 孔雀青' if not girl else '圆版 · 朱红',c2,mask=smooth(402,401,np.hypot(X-cx,Y-cy)))
    P.add('建筑阴影',b,.63,'multiply',smooth(402,401,np.hypot(X-cx,Y-cy)))
    P.add('粗网点',ink,.43,'multiply',dots(b,6.4,.48)*.85)
    P.group('02  门框与轨迹')
    accent='#ffe596'
    P.add('金环',orbit(cx,cy,423,423,.07,accent,2,stars=[(.39,10),(2.61,6.3),(3.25,10),(5.33,5)]),.94)
    P.add('副金环',orbit(cx,cy,448,448,0,accent,.85),.83)
    P.add('门框 · 内侧',path('M 83 854 L 83 81 L 918 81 L 918 863',accent,2),.8)
    P.add('门框 · 镀金',path('M 70 852 L 70 68 L 930 68 L 930 853',accent,.92),.92)
    P.group('03  人物与叠色')
    P.add('原画备份',cel,smart=True,hidden=True)
    P.add('错版边缘',CHALK if girl else '#f1b448',mask=edge(m,3.1))
    P.add(old,art,mask=m,smart=True)
    shield=glow(663,316,196,118) if girl else glow(269,246,113,123)
    P.add('网点 · 衣褶与发梢',ink,.48,'multiply',dots(art,5.5,-.48)*arr(m)*(1-shield*.98))
    if not girl:
        P.light('水面 · 蓝色耀斑','#23e4e4',[(55,135,170,34,.12),(448,57,143,6),(620,123,185,2)],.32)
    else:
        P.light('暖色反光','#ffa84d',[(422,417,151,58,1.2)],.43)
    P.group('04  撕纸与远景')
    ramp=665+.12*(X-500)*(1 if girl else -1)
    lower=fit('s0.jpg',1638,-626,-103,(0,1680,1030,2390)) if girl else fit('s0.jpg',1680,-51,-97,(1950,1700,2958,2400))
    lower=grade(lower,['#0e1324','#371329','#a43630','#ff763a','#ffdea1'] if girl else ['#07132a','#0d3543','#106965','#72cba4','#fff4c2'],.82,16,220,1.19,30)
    rd=np.random.default_rng(820+n)
    delta=0
    for f,t in [(15,44),(5,148),(2,750)]:
        delta+=f*(arr(Im.fromarray(rd.integers(0,256,(1,t),dtype=np.uint8)).resize((S,1),Im.Resampling.BILINEAR))-.5)
    ch=ramp+delta
    P.add('纸边 · 浅色',CHALK,mask=smooth(-.4,.4,Y-ch+11))
    P.add('花丛 · 独立前景',lower,mask=smooth(-.4,.4,Y-ch),smart=True)
    P.add('底部 · 暗墨',ink,.76,'multiply',smooth(510,840,Y)*smooth(-.4,.4,Y-ch))
    P.add('印刷颗粒',ink,.41,'multiply',dots(lower,3.85)*smooth(-.4,.4,Y-ch))
    P.group('05  字标与钥匙')
    center=147 if girl else 857
    a1='岩戸鈴芽' if girl else '宗像草太'
    v=label(a1,'ship',58,(center,310),fg,0,tracking=.32,vertical=True)
    P.add(a1,v)
    ty='Suzume' if girl else 'Souta'
    tit=label(ty,'cormr',652 if girl else 573,(412 if girl else 610,829),CHALK,-4 if girl else 4,520)
    P.letters(ty,tit,'#060e2c',.8)
    P.add('绳结 · 延长线',path('M-25 962 C215 777 543 1073 862 731 C945 650 868 594 781 591' if girl else 'M1045 964 C730 885 354 1081 155 755 C121 702 106 656 129 614',accent,2.2))
    if girl:key(P,860,743,22,1.03)
    else:key(P,164,743,-20,1.09)
    flurry(P,26+n,['#fece54','#fef2bc','#ed4e34','#ffad28'] if girl else ['#ffd25e','#e3ffc9','#e08f32','#42cdb7'],28,(634,299,234,260) if girl else (298,198,184,209),(0,0,1000,715))
    P.add('碎金',dust(301+n,310,maxr=1.75,flare=.04,c='#ffcf70'),.88,'screen',1-smooth(.03,.23,shield))
    P.finish(.48)
def portal():
    P=Poster(8,'08 铃芽户缔 · 常世之门')
    P.group('01  水面上的废墟')
    ruins=fit('s3.jpg',1100,-53,-122)
    P.add('积水与云',grade(ruins,['#050d2d','#0b2c63','#12659a','#05aec0','#92f5ed','#fff6cd'],.81,13,247,1.1,26),smart=True)
    milk=fit('s0.jpg',1710,-346,-10)
    P.add('星河',milk,mask=smooth(241,105,Y)*smooth(505,307,abs(X-494)),smart=True)
    P.add('夜色',sky([(0,'#091134'),(.56,'#333274'),(1,'#155274')]),.63,'multiply',smooth(618,132,Y))
    P.add('水深','#082951',.83,'multiply',smooth(725,1000,Y))
    starfield(P,92,435)
    P.group('02  门后的星空')
    P.light('曙色','#ff9348',[(235,598,305,63,-.26)],.73,'linear dodge')
    P.add('星座',orbit(500,577,373,373,.71,'#fff6cc',.9,(2.02,6.11),[(3,5),(4.58,11),(5.13,4.3)]),.67)
    P.group('03  门和倒影')
    W=391;x=327;y=191
    door=fit('s0.jpg',W,x,y,(900,300,2100,2200))
    m=contour(DOOR,W,x,y,600)
    g=grade(door,['#10122d','#2b3864','#5d9dd8','#a8f9f6','#ffedc5'],.19,8,245,1.08,43)
    foot=E(775)
    indx=np.arange(S)
    rd=np.random.default_rng(8)
    offsets=np.int32((np.sin(indx/K*.31)*8+np.sin(indx/K*1.88)*1.2+rd.standard_normal(S)*4.3)*K)
    rows=np.clip(np.int32(foot-(indx-foot)*1.33+rd.standard_normal(S)*K*2),0,S-1)
    def reflect(img):return Im.fromarray(np.asarray(img)[rows[:,None],np.clip(indx[None,:]+offsets[:,None],0,S-1)])
    P.add('倒影 · 水波',reflect(g),.62,mask=arr(reflect(m))*smooth(769,784,Y)*smooth(1030,822,Y))
    P.add('侧光 · 门沿','#ffce72',.85,'screen',ringmask(m,2.15))
    P.add('铃芽与草太 · 门槛',g,mask=m,smart=True)
    P.light('逆光 · 门把手','#fd873d',[(373,635,76,75),(373,635,208,1.6)],.89,'linear dodge')
    P.light('逆光 · 脚下水面','#45fbff',[(507,779,203,13),(534,914,178,11)],.46)
    P.group('04  水纹与风')
    for i,(rx,ry) in enumerate([(262,23),(283,31),(336,45)]):
        P.add('近水波光 '+str(i+1),orbit(501,783,rx,ry,0,'#acffff',1.12,(0,pi),[(.48,3),(1.72,4),(2.92,4.4)]),.64,'screen')
    flurry(P,530,['#fdd458','#59b9a8','#ffb34f','#ffc6bd','#f97741'],51,(501,497,146,222),(5,133,1000,898))
    P.add('萤火',dust(809,240,(23,318,977,971),.07,'#fce59e',1.44),.77,'screen')
    P.group('05  题字')
    P.letters('すずめの戸締まり',label('すずめの戸締まり','ship',551,(500,112),'#fffbea',0,tracking=.135),'#060e2c',.76)
    P.finish(.30)

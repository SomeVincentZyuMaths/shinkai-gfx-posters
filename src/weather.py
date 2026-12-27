from atelier import *
HINA="""M151 -10 C144 34 154 48 171 52 Q164 90 187 101 L188 126 192 98 Q207 127 223 128 Q234 126 246 89 L247 60 259 99 262 124 Q258 148 261 171 Q263 187 305 200 L299 215 C268 218 247 247 204 285 Q104 343 72 352 Q56 327 24 293 L-10 240 L-10 416 37 422 93 423 Q153 391 205 373 L296 326 318 326 Q342 387 361 430 L689 430 Q696 391 604 350 Q589 308 569 276 L755 317 755 255 Q651 230 610 218 Q558 189 523 186 Q512 161 481 179 L515 121 Q556 83 523 54 Q618 109 640 42 L653 24 684 0 688 -10 Z"""
HODAKA="""M337 436 Q340 332 400 290 L410 272 425 264 C426 249 421 239 420 220 Q419 211 412 209 C389 202 383 200 391 183 Q392 172 399 171 L409 166 Q397 164 395 157 Q390 156 392 147 L392 130 Q392 124 411 119 L412 105 395 109 Q404 104 427 72 L408 69 Q418 70 435 65 C497 41 572 102 552 164 Q547 188 519 207 Q516 210 507 224 L511 210 Q484 228 485 238 Q524 247 522 322 L527 436 Z"""
TEAL=['#0d1033','#102f64','#226395','#55b7c5','#b6f2e1','#fff7cf']
WARM=['#0f1a40','#23405d','#8c8490','#f3b880','#fff6c2']
def drops(P,seed,n,area=(0,0,1000,1000),avoid=None):
    rd=random.Random(seed);a=empty()
    for i in range(n):
        x=rd.uniform(area[0],area[2]);y=rd.uniform(area[1],area[3])
        if avoid and ((x-avoid[0])/avoid[2])**2+((y-avoid[1])/avoid[3])**2<1:continue
        r=rd.random()**3*20+1.7
        r=round(E(r)); h=round(r*rd.uniform(1.15,2.2))
        xx,yy=np.meshgrid(np.arange(-r-2,r+3)/r,np.arange(-h-2,h+3)/h)
        rho=np.hypot(xx,yy)
        within=np.clip((1-rho)*r,0,1)
        edge=np.exp(-((rho-.95)/.065)**2)
        glint=np.exp(-(((xx-.38)/.24)**2+((yy+.65)/.18)**2))
        tint=(xx*.7-yy)*.5+.45
        alpha=(.09+edge*.60+.48*np.exp(-((rho-.71)/.25)**2)*np.clip(tint,0,1)+glint)
        col=np.clip(np.array([22,121,188])+(np.clip(tint,0,1)*.50+edge*.62+glint*1.1)[:,:,None]*[218,150,113],0,255)
        rgba=np.dstack((col,255*np.clip(alpha*within,0,1))).astype('uint8')
        drop=Im.fromarray(rgba).rotate(rd.uniform(-42,40),Im.Resampling.BICUBIC,expand=True)
        a.alpha_composite(drop,(E(x)-r,E(y)-h))
    P.add('近景 · 悬浮雨滴',a,.85)
def rain(P,seed,amount,angle=-.11,blur=.2):
    a=empty();d=ID.Draw(a);rd=random.Random(seed)
    for i in range(amount):
        x=rd.uniform(-80,1050); y=rd.uniform(-60,1070); l=rd.uniform(13,95)*rd.uniform(.3,1)
        d.line((E(x),E(y),E(x+angle*l),E(y+l)),fill=(190,240,255,rd.randrange(28,144)),width=max(1,E(rd.uniform(.3,1.5))))
    P.add('雨线 · 同向',a.filter(FL.GaussianBlur(blur*K)),.56,'screen')
def corona(P,cx,cy,r,shade=1):
    q=np.hypot(X-cx,Y-cy)
    safe=(1-smooth(591,661,Y)*smooth(146,62,abs(X-498))) if cy>400 else 1
    P.light('光环 · 暖侧','#ff8f5d',np.exp(-((q-r)/9)**2)*safe,.33*shade)
    P.light('光环 · 冷侧','#83fdfe',np.exp(-((q-r+5)/4.6)**2)*safe,.43*shade)
    P.add('日晕',orbit(cx,cy,r-13,r-13,ink='#fffce5',w=.75,stars=[(.63,4.8),(3,4),(4.53,3.6),(5.62,6.2)]),.63*shade,'screen',safe if cy>400 else None)
def burst(P,cx,cy,width,seed=42):
    rays=empty();d=ID.Draw(rays); rd=random.Random(seed)
    for _ in range(136):
        a=rd.uniform(0,2*pi);l=rd.uniform(width*.06,width*1.16);t=rd.expovariate(1/.009)
        d.polygon([(E(cx),E(cy)),(E(cx+l*cos(a-t)),E(cy+l*sin(a-t))),(E(cx+l*cos(a+t)),E(cy+l*sin(a+t)))],fill=(255,232,175,rd.randint(9,79)))
    P.add('穿云光束',rays.filter(FL.GaussianBlur(2.1*K)),.75,'screen',smooth(width,width*.1,np.hypot(X-cx,Y-cy)))
    P.light('空气 · 金黄','#ffb862',[(cx,cy,width*.35,width*.3)],.56,'linear dodge')
    P.light('太阳 · 十字耀斑','#fffcdb',[(cx,cy,width*.83,1.3),(cx,cy,1.3,width*.33),(cx,cy,9,9)],.95,'linear dodge')
def make(n):
    if n==5:return clear()
    girl=n==4
    P=Poster(n,'04 天气之子 · 天野阳菜' if girl else '06 天气之子 · 森岛帆高')
    P.group('01  云海')
    if girl:
        bg=fit('t0.jpg',1040,-40,-145)
        P.add('天顶 · 云与鱼',grade(bg,TEAL,.61,0,249,1.17,18),smart=True)
        P.add('上空澄蓝',sky([(0,'#094d94'),(.5,'#1a71cf'),(1,'#95f4fa')]),.74,mask=smooth(610,170,Y+.15*X))
        P.add('远水光影',dust(115,460,(0,0,1000,860),.02,'#acf8ff',2.2),.74,'screen')
        P.group('02  气流与水环')
        for i,r in enumerate([253,268,297]):
            P.add('涟漪 '+str(i+1),orbit(471,353,r*2.35,r,-.61,'#e4ffff',(.7,2,1)[i],stars=[(3.77,7),(1.06,4.6)]),.59,'screen')
        drops(P,35,90)
        W,x,y=1590,-146,-9
        cel=fit('tn3.jpg',W,x,y)
        mat=arr(contour(HINA,W,x,y,750))*smooth(866,683,Y-.05*X)
        grad=grade(cel,['#0c234f','#0f5078','#4c96bd','#ffe5bb','#fffbe3'],.22,7,254,1.025,29)
    else:
        bg=fit('tn4.jpg',1900,-520,-34)
        P.add('风云 · 雨幕',grade(bg,TEAL,.93,42,233,1.22,17),smart=True)
        P.add('远端雨云',grade(fit('t0.jpg',1200,-20,-565),TEAL,.76,17,245,1.11),.73,'multiply')
        P.add('冷色天光',sky([(0,'#e9ffeb'),(.18,'#50d7eb'),(.76,'#065d86'),(1,'#081233')]),.8,'overlay')
        P.group('02  侧逆光')
        P.light('太阳雨 · 斜切','#ffe6a8',[(256,119,358,155,-.42),(267,171,43,699,.73)],.75)
        corona(P,273,155,281,.83)
        burst(P,298,145,343)
        rain(P,13,1190,-.14,.38)
        W,x,y=1900,-520,-34
        cel=fit('tn4.jpg',W,x,y)
        mat=arr(contour(HODAKA,W,x,y,750,1.5))
        grad=grade(cel,['#0b0c22','#131e34','#2e4454','#467589','#a3dadd','#fff2ca'],.78,9,214,1.04,30)
    P.group('03  人物')
    P.add('原画备份',cel,smart=True,hidden=True)
    edge0=arr(ringmask(bw(mat),2.4))*(.18+.82*glow(340,292,283,205))
    P.add('轮廓 · 透射光','#fff6af',.95,'screen',edge0)
    P.add('阳菜 · 风中回望' if girl else '帆高 · 仰望',grad,mask=mat,smart=True)
    if girl:
        front=grade(fit('t0.jpg',1160,-40,-541),TEAL,.51,18,239,1.27,48)
        P.add('云层 · 身前',front,mask=smooth(575,866,Y+.07*X))
        P.add('蓝色水幕',sky([(0,'#16529e'),(1,'#091e57')]),.78,'multiply',smooth(496,910,Y+.1*X))
        P.light('晨光 · 掠过肩头','#ffe190',[(895,208,182,110,-.29),(797,244,404,4,-.42)],.53,'screen')
        P.light('蓝光 · 发丝','#3994fc',[(276,90,160,95,.86),(396,660,405,67,-.5)],.39)
        P.group('04  字与倒影')
        P.letters('Hina',label('Hina','pinyon',555,(378,719),'#fffbea',8),'#060e2c',.83)
        P.letters('天野陽菜',label('天野 陽菜','ship',193,(372,868),'#fffbe2',8,tracking=.32),'#060e2c')
        P.group('05  水珠')
        drops(P,4,62,avoid=(517,248,254,306))
        P.add('水花',dust(65,560,maxr=2.32,flare=.033),.63,'screen',1-glow(524,239,144,115)*.95)
    else:
        P.add('左下阴影','#081937',.85,'multiply',smooth(430,849,Y-.10*X))
        P.light('蓝色漏光','#00cbf9',[(916,754,165,281,.54),(417,681,240,2)],.38)
        P.light('眉间反光','#ffc176',[(536,220,41,53),(521,157,28,195,.66)],.43)
        P.group('04  雨声')
        rain(P,5,720,-.14,.70)
        P.add('溅起的细雨',dust(525,277,c='#72dfe6',maxr=1.9),.75,'screen')
        P.group('05  字与水波')
        P.add('平静的水纹',orbit(436,851,559,86,-.092,'#b8edf4',.78,stars=[(-1.27,6.3),(2.38,4)]),.55)
        P.letters('Hodaka',label('Hodaka','pinyon',732,(439,691),'#f7f6de',6),'#060e2c',.96)
        P.letters('森嶋帆高',label('森嶋 帆高','ship',193,(427,869),'#fffbea',6,tracking=.32),'#060e2c')
    P.finish(.28)
def clear():
    P=Poster(5,'05 天气之子 · 云间放晴')
    P.group('01  云层断面')
    high=fit('t0.jpg',1024,-12,0)
    P.add('云上草原',grade(high,TEAL,.35,3,242,1.16,35),smart=True)
    P.add('蓝色天顶','#084a9d',.67,'multiply',smooth(380,0,Y))
    P.add('高空 · 水汽',dust(601,289,(0,0,1000,430),.03,'#b1ffff',1.4),.9,'screen')
    P.group('02  天台')
    W=1300;x=-150;y=279
    cel=fit('tn2.jpg',W,x,y)
    P.add('原画 · 两人',cel,smart=True,hidden=True)
    back=grade(cel,WARM,.56,12,234,1.13,42)
    ma=smooth(290,486,Y+.085*(X-540))
    P.add('雨停 · 栏杆与背影',back,smart=True,mask=ma)
    P.add('脚下余荫','#05284c',.7,'multiply',smooth(728,998,Y))
    P.group('03  碎云与太阳雨')
    sx=580;sy=487
    corona(P,sx,sy,282,.95)
    burst(P,sx,sy,405)
    P.light('余晖 · 两人之间','#ffbd56',[(511,642,95,206,.4),(880,387,197,42,-.21)],.45)
    P.group('04  日光显影')
    P.letters('天気の子',label('天気の子','ship',358,(503,149),'#fdfdf0',0,tracking=.22),'#060e2c')
    P.group('05  乘风')
    P.add('光点 · 花粉',dust(514,221,(0,435,1000,1000),.059,'#fff5a8',1.56),.82,'screen')
    le=empty();rd=random.Random(875)
    for i in range(32):
        x=rd.uniform(0,1000);y=rd.uniform(119,1000)
        if 323<x<676 and y<290: continue
        if 355<x<706 and y>648: continue
        r=rd.uniform(3,20);theta=rd.uniform(-.9,1)
        c=rd.choice(['#fac240','#f8ff90','#439c72','#0c7377','#b1b62a'])
        sxv=r*cos(theta);syv=r*sin(theta)
        p=path(f'M{x} {y} q{sxv*.1} {syv-r*.32} {sxv} {syv} Q{x+sxv*.35} {y+r*.36} {x} {y} Z',c)
        le.alpha_composite(p)
    P.add('碎叶 · 风向',le,.9)
    P.finish(.33)

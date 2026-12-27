from atelier import *
BOY="""M-10 518 Q5 492 11 452 Q11 400 43 382 L98 324 113 302 108 307 108 281 Q104 289 93 292 Q105 282 96 257 L92 237 Q87 250 76 255 Q81 251 89 191 L67 199 Q75 192 105 153 L79 151 Q105 139 118 134 Q118 114 155 91 L141 118 Q188 94 207 89 Q198 105 185 115 Q199 109 258 114 L232 120 Q274 143 294 147 Q289 153 263 150 Q281 168 300 216 Q286 211 282 203 L284 264 Q279 258 278 248 Q269 269 271 285 L265 272 258 288 Q254 289 257 307 L272 312 Q288 314 287 399 L295 454 Q298 472 276 490 L275 521 Q287 552 285 577 L286 635 L260 635 243 549 245 633 -10 633 Z"""
GIRL="""M15 458 L60 331 55 315 C45 319 32 291 28 279 Q20 274 20 266 Q24 255 40 244 L55 243 61 228 66 206 Q68 198 74 202 L89 181 Q76 165 75 155 Q61 168 59 180 Q55 184 50 179 L53 167 Q42 164 55 143 L70 115 Q73 98 79 88 L66 102 Q66 89 90 68 Q115 45 130 55 Q142 41 163 60 Q193 78 199 106 Q215 88 246 86 L219 102 Q249 97 261 119 L245 116 Q257 130 265 131 Q262 142 241 138 L247 153 Q238 142 202 127 Q224 153 209 166 Q197 179 190 168 L189 159 L184 175 Q192 175 193 186 L184 190 Q190 203 200 203 Q203 191 220 191 Q229 203 211 208 Q190 211 176 189 L170 183 151 186 Q168 234 163 297 Q169 318 173 329 L172 344 153 355 153 384 175 409 169 426 179 461 Z"""
def starfield(P,seed,h=1000):
    P.add('星尘 · 远景',dust(seed,1400,(0,0,1000,h),.035,'#ffefd6',1.07),.85,'screen')
    P.add('散焦星点',dust(seed+2,92,(0,0,1000,h),.06,'#a6f2ff',2.2).filter(FL.GaussianBlur(.75*K)),.85,'screen')
def portrait(n):
    boy=n==1
    P=Poster(n,'01 你的名字 · 立花泷' if boy else '03 你的名字 · 宫水三叶')
    P.group('01  东京的天空' if boy else '01  黄昏的天空')
    cream='#fff7df';deep='#0c2652'
    if boy:
        W,x,y=780,-140,-130
        m=contour(BOY,W,x,y,350)
        src=fit('k1.jpg',W,x,y,(200,180,550,800))
        back=fit('k1.jpg',1070,-35,-12,(945,0,1870,920))
        back=grade(back,['#082042','#33558a','#1bb0d2','#9ce0ec','#fff4d7'],.86,12,236,1.1,28)
        P.add('街景 · 青金套色',back,smart=True)
        P.add('上空 · 渐变',sky([(0,'#0440a2'),(.53,'#35c5d7'),(1,'#fbe3ba')]),.74,mask=smooth(530,80,Y))
        P.add('建筑网点',deep,.38,'multiply',dots(back,4.2)*smooth(300,600,X))
        cent=(365,410);rad=335
        cm='#fcf1d4'
        color=['#111a38','#1c385e','#658ba9','#bbdbd7','#fff3d4']
        amt=.37
        P.add('纸面裁口',cm,.96,mask=contour('M 343 548 L 1010 263 L 1010 663 L 335 790 Z',1000))
        P.add('薄纸中的云',back,.24,'multiply',contour('M 343 548 L 1010 263 L 1010 663 L 335 790 Z',1000))
    else:
        W,x,y=890,325,-62
        m=contour(GIRL,W,x,y,300)
        hole=contour('M194 143 Q198 142 199 134 Q222 158 196 168 Q188 166 194 143 Z M 51 158 L59 148 L53 163 Z M47 277 L55 269 54 283 Z',W,x,y,300)
        m=IC.subtract(m,hole)
        src=fit('k1.jpg',W,x,y,(700,540,1000,980))
        back=fit('k7.png',1550,-160,-82)
        back=grade(back,['#11162f','#354487','#a56caf','#ff957c','#ffecb2'],.86,4,224,1.08,28)
        P.add('入夜 · 西沉',back,smart=True)

        town=fit('k1.jpg',1100,-45,250,(976,230,1876,982))
        town=grade(town,['#130f39','#4d3066','#b65770','#ff926a','#ffec9d'],.92,10,225,1.12)
        P.add('灯火 · 远景',town,.93,mask=smooth(475,873,Y+.25*X))
        P.add('暮色网点',deep,.4,'multiply',dots(town,4)*smooth(580,870,Y))
        starfield(P,61,655)
        cent=(654,434);rad=354
        cm='#ffad71'
        color=['#161334','#553253','#bb5953','#ffac84','#ffefd4'];amt=.23
    P.group('02  纸月和轨道')
    distance=np.hypot(X-cent[0],Y-cent[1])
    disk=smooth(rad+.65,rad-.65,distance)
    P.add('圆形墨版',cm,.85,mask=disk)
    P.add('圆心 · 透景',back,.28,'multiply',mask=disk)
    P.add('细网 · 半调',deep if boy else '#b63849',.34,'multiply',dots(back,4.3)*disk*.85)
    P.add('经纬 · 金线',orbit(*cent,rad+20,rad+20,ink=cream,w=1.2,stars=[(0,5),(3.69,8),(4.21,4),(5.4,5)]))
    P.add('偏心轨道',orbit(*cent,560,218,-.53 if boy else .44,cream,1.3,stars=[(.52,8),(2.86,6),(3.41,10)]),.9)
    if boy:
        ribbon(P,'M -10 235 C 207 131 549 201 699 267 C 852 339 897 189 819 214 C 756 233 926 364 1030 348','#e31c2a',5,'结绳 · 后环')
    else:
        ribbon(P,'M -10 299 C 189 410 301 239 191 244 C 95 258 346 391 568 353 C 804 318 974 301 1010 163','#ee2725',5,'结绳 · 后环')
        for path0 in ['M 921 244 Q 1002 330 964 342 Q 953 344 949 331','M 706 100 Q 784 52 847 96 Q 873 115 868 135']:
            a=path(path0,'#12142f',3);P.add('发梢 · 细线',a,.58)
    P.group('03  人物与印刷')
    P.add('原画 · 保留',src,smart=True,hidden=True)
    P.add('外沿 · 朱砂套色','#ef3e33',.87,mask=arr(IC.offset(m,(1 if boy else -1)*E(6),E(1)))*(Y>2)*((X>7) if boy else (X<991)))
    P.add('纸白切边',cream,mask=edge(m,2.05 if boy else 1.5))
    cel=grade(src,color,amt,lo=8,hi=241,contrast=1.08 if boy else 1.01,sharp=47 if boy else 20)
    P.add('泷 · 木漏れ日' if boy else '三叶 · 回头',cel,mask=m,smart=True)
    f=glow(281,397,148,165) if boy else glow(643,313,138,131)
    P.add('半调 · 面部保护',deep,.42,'multiply',dots(cel,4,-.59)*arr(m)*(1-.86*f))
    P.add('衣褶压暗','#112048' if boy else '#361338',.46,'multiply',arr(m)*smooth(586,966,Y))
    P.light('肩线 · 反光','#ffad68' if boy else '#ff7f5b',[(506,556,109,84)] if boy else [(461,573,120,110)],.56)
    P.group('04  字标与红线')
    if boy:
        P.letters('Taki',label('Taki','bod',398,(726,483),deep,8,485))
        P.letters('立花瀧',label('立花 瀧','ship',149,(747,628),deep,8,tracking=.28))
        ribbon(P,'M -30 818 C 128 954 183 819 319 791 C 447 765 472 857 391 874 C 283 896 349 724 614 596 Q 959 428 1050 159','#ec263b',6.4,'组纽 · 穿过字标')
        astral(P,912,334,14,'#fff9d2')
    else:
        P.letters('Mitsuha',label('Mitsuha','corm',472,(278,504),cream,-5,560),'#060e2c')
        P.letters('宮水三葉',label('宮水 三葉','ship',180,(232,606),cream,-5,tracking=.31),'#060e2c')
        ribbon(P,'M -30 377 Q 158 377 442 618 C 688 821 728 792 698 724 C 657 638 559 869 1040 750','#fe3341',7.8,'组纽 · 回环')
        astral(P,338,532,14,'#ffdeaa')
    P.group('05  大气与散焦')
    P.add('逆光微尘',dust(230+n,235,flare=.07,c=cream,maxr=2.1),.88,'screen',1-smooth(.09,.52,f))
    P.light('漏光', '#50caf9' if boy else '#ff6e53',[(45,960,160,85)] if boy else [(905,928,150,114)],.68)
    P.finish(.39)
def meteor(P,x,y,dx,dy,col,weight):
    dist=np.hypot(dx,dy); c=dx/dist;s=dy/dist
    u=(X-x)*c+(Y-y)*s;v=(Y-y)*c-(X-x)*s
    a=smooth(-3,12,u)*np.exp(-abs(u)/520)
    q=np.abs(v)/(1+.043*np.abs(u))
    P.light('彗尾 · 辉光',col,(np.exp(-q**2*.03)*.54+np.exp(-q*.37)*.89)*a*weight,.88,'linear dodge')
    P.light('彗核 · 白', '#fff7eb',np.exp(-q**2*3)*a,.89)
    rd=random.Random(x); st=empty();d=ID.Draw(st)
    for j in range(460):
        z=rd.random()*dist;p=rd.gauss(0,.048*z+2);xx=x+c*z-s*p;yy=y+s*z+c*p
        length=rd.expovariate(.18)
        d.line((E(xx),E(yy),E(xx+c*length),E(yy+s*length)),fill=(*RGB('#f9fffb' if rd.random()<.5 else col),rd.randint(35,236)),width=rd.choice([1,1,E(1.1)]))
    P.add('星屑',st,.88,'screen')
    P.light('星核 · 亮边',col,[(x,y,22,22),(x,y,48,3)],.9,'linear dodge')
    astral(P,x,y,9,'#fffbea')
def names():
    P=Poster(2,'02 你的名字 · 黄昏之时')
    P.group('01  暮与夜')
    bg=fit('k7.png',1024,-10,-121)
    sky0=grade(bg,['#080e42','#162e78','#563e9f','#eb728d','#ffe698'],.72,3,205,1.10)
    P.add('星幕 · 逢魔时',sky0,smart=True)
    P.add('近天顶 · 深蓝','#100f38',.6,'multiply',smooth(329,1,Y))
    starfield(P,59,482)
    P.group('02  彗星与余迹')
    meteor(P,408,290,447,-422,'#1edbff',1)
    meteor(P,633,222,156,-340,'#ff475f',.84)
    P.add('彗星轨迹',orbit(465,701,684,547,-.21,'#ffd6bd',.72,(3.04,6.16),[(3.98,5),(5.19,4.6)]),.60)
    P.group('03  地平线与人物')
    both=fit('k0.jpg',1052,-26,336)
    P.add('原画 · 两人',both,hidden=True,smart=True)
    tone=grade(both,['#0f0c2a','#31224b','#743d78','#e4647c','#feb772','#fff1b4'],.81,28,247,1.1,32)
    ma=smooth(389,544,Y)
    P.add('日暮 · 山坡与城市',tone,mask=ma,smart=True)
    P.add('下缘入夜','#34134e',.53,'multiply',smooth(636,987,Y))
    P.light('远处的暮光','#ff8560',[(500,701,240,74),(500,696,2,214)],.72,'linear dodge')
    P.light('薄光线','#ffe8b4',[(500,698,478,1.25),(500,698,109,5.55)],.88)
    P.group('04  题字')
    P.letters('君の名は。',label('君の名は。','ship',368,(505,390),'#fffbed',tracking=.18),'#060e2c',.84)
    P.group('05  前景')
    P.add('萤火',dust(13,195,(0,530,1000,1000),.06,'#ffdfa4',1.9),.77,'screen')
    P.finish(.34)

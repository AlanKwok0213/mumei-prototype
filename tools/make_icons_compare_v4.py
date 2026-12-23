from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
import os
R='/workspace/mumei-prototype/'
V3=R+'web-preview/options/icons_v3/'; BW=R+'web-preview/options/icons_v4_bw/'; CO=R+'web-preview/options/icons_v4_color/'
FB='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
f=lambda s: ImageFont.truetype(FB,s,index=3)
GOLD=(214,176,104); TXT=(226,216,196); DIM=(160,150,132)
W=1600; H=2660
bg=Image.open(R+'screenshots/map_option_a_icons3.png').convert('RGB').crop((600,380,1000,500)).resize((W,H))
bg=ImageEnhance.Brightness(bg.filter(ImageFilter.GaussianBlur(18))).enhance(0.28)
S=bg.convert('RGBA'); d=ImageDraw.Draw(S)
def L(p): return Image.open(p).convert('RGBA')
types=[('start','起點'),('battle','戰鬥'),('elite','精英'),('chest','寶箱'),('shop','商人'),('rest','休息'),('event','事件'),('boss','頭目')]
LX=250; CW=(W-LX-20)/8
def cx(i): return int(LX+CW*i+CW/2)
def lab(x,y,t,s=22,c=TXT,anchor='mm'): d.text((x,y),t,font=f(s),fill=c,anchor=anchor)
def node(ring,glyph,size,state=None,boss=False):
    if boss: size=int(size*58/46)
    im=Image.new('RGBA',(size,size)); im.alpha_composite(L(ring).resize((size,size),Image.LANCZOS))
    g=int(size*0.78); o=(size-g)//2
    im.alpha_composite(L(glyph).resize((g,g),Image.LANCZOS),(o,o))
    if state=='locked':
        a=im.split()[3]; rgb=im.convert('RGB')
        rgb=ImageEnhance.Color(rgb).enhance(0.7); rgb=ImageEnhance.Brightness(rgb).enhance(0.62)
        im=rgb.convert('RGBA'); im.putalpha(a)
    return im
def glow(canvas,x,y,size,state):
    if state not in ('cur','open'): return
    rad=int(size*(0.75 if state=='cur' else 0.62)); m=Image.new('L',canvas.size,0)
    ImageDraw.Draw(m).ellipse((x-rad,y-rad,x+rad,y+rad),fill=int(190 if state=='cur' else 140))
    m=m.filter(ImageFilter.GaussianBlur(size*0.22))
    gl=Image.new('RGBA',canvas.size,(150,200,255,0)); gl.putalpha(m); canvas.alpha_composite(gl)

d.text((40,40),'地圖圖標  v3 vs v4',font=f(44),fill=GOLD)
d.text((470,66),"上：icons_v3（彩色、舊骷髏、暗銅框）　中：v4 彩色＋邪惡骷髏＋彩色琺瑯框　下：v4 黑白＋邪惡骷髏＋彩色琺瑯框（紫骷髏保留紫色）",font=f(17),fill=DIM,anchor="lm")
for i,(t,n) in enumerate(types): lab(cx(i),125,n,26,GOLD)

rows=[('v3 彩色',V3,lambda t:V3+'marker_v3.png'),('v4 彩色·邪惡骷髏',CO,lambda t:CO+'marker_'+t+'.png'),('v4 黑白·邪惡骷髏',BW,lambda t:BW+'marker_'+t+'.png')]
# enlarged glyphs
y0=150
for r,(name,p,_) in enumerate(rows):
    yy=y0+r*170
    lab(30,yy+80,name,22,GOLD,'lm')
    for i,(t,n) in enumerate(types):
        g=L(p+'icon_'+t+'.png').resize((150,150),Image.LANCZOS); S.alpha_composite(g,(cx(i)-75,yy+5))
lab(30,y0-12,'放大原圖',18,DIM,'lm')

# rings alone enlarged
yr=y0+3*170+10
lab(30,yr+75,'圓框（放大）',22,GOLD,'lm'); lab(30,yr+105,'按節點類型上色',17,DIM,'lm')
m=L(V3+'marker_v3.png').resize((140,140),Image.LANCZOS)
for i in range(8): S.alpha_composite(m,(cx(i)-70,yr+5))
for i,(t,n) in enumerate(types):
    S.alpha_composite(L(CO+'marker_'+t+'.png').resize((140,140),Image.LANCZOS),(cx(i)-70,yr+150))
lab(30,yr+220,'v4 彩色琺瑯＋寶石框（v4 彩色／黑白共用）',17,DIM,'lm')

# map-size nodes enlarged 3x with rings
ym=yr+310
lab(30,ym-8,'地圖實際大小 ×3（連圓框）',22,GOLD,'lm')
for r,(name,p,ring) in enumerate(rows):
    yy=ym+18+r*175
    lab(30,yy+75,name,21,GOLD,'lm')
    for i,(t,n) in enumerate(types):
        nd=node(ring(t),p+'icon_'+t+'.png',46,boss=(t=='boss'))
        nd=nd.resize((nd.width*3,nd.height*3),Image.NEAREST)
        S.alpha_composite(nd,(cx(i)-nd.width//2,yy+85-nd.height//2))

# true map size 1:1 and states
ys=ym+18+3*175+10
lab(30,ys,'原大 1:1　左：v3　中：v4 彩色　右：v4 黑白',22,GOLD,'lm')
for i,(t,n) in enumerate(types):
    for k,(name,p,ring) in enumerate(rows):
        nd=node(ring(t),p+'icon_'+t+'.png',46,boss=(t=='boss'))
        S.alpha_composite(nd,(cx(i)+(k-1)*52-nd.width//2,ys+50-nd.height//2+30))
# states row
yst=ys+120
lab(30,yst,'節點狀態',22,GOLD,'lm'); lab(30,yst+28,'（可到達發光／目前位置發光／未解鎖變暗）',16,DIM,'lm')
stypes=[('chest','open','可到達'),('event','locked','未解鎖'),('battle','cur','目前位置'),('elite','locked','未解鎖'),('shop','open','可到達'),('rest','locked','未解鎖'),('boss','locked','未解鎖')]
for r,(name,p,ring) in enumerate(rows[1:]):
    yy=yst+60+r*90
    lab(LX-20,yy+40,name,19,TXT,'rm')
    for i,(t,stt,sn) in enumerate(stypes):
        size=46; nd=node(ring(t),p+'icon_'+t+'.png',size,state=stt,boss=(t=='boss'))
        x=cx(i)+40; y=yy+42
        tmp=Image.new('RGBA',S.size); glow(tmp,x,y,size,stt); S.alpha_composite(tmp)
        if stt=='cur': S.alpha_composite(L(p+'icon_'+t+'.png').resize((0,0)) if False else Image.new('RGBA',(1,1)))
        S.alpha_composite(nd,(x-nd.width//2,y-nd.height//2))
        lab(x,yy+94,sn,16,DIM)

# difficulty
yd=yst+60+2*90+70
d.line((40,yd,W-40,yd),fill=(110,90,50),width=2)
diffs=[('1','難度·低',1),('2','難度·中',2),('3','難度·高',3),('4','難度·最難',1)]
for j,(k,n,c) in enumerate(diffs): lab(LX+170+j*300,yd+30,n,24,GOLD)
drows=[('v3 彩色',V3,150),('v4 彩色·邪惡',CO,150),('v4 黑白·邪惡',BW,150)]
for r,(name,p,sz) in enumerate(drows):
    yy=yd+60+r*160
    lab(30,yy+75,name,21,GOLD,'lm')
    for j,(k,n,c) in enumerate(diffs):
        sk=L(p+'icon_diff'+k+'.png').resize((96,96),Image.LANCZOS)
        tot=c*96+(c-1)*4
        for q in range(c): S.alpha_composite(sk,(LX+170+j*300-tot//2+q*100,yy+28))
yy=yd+60+3*160+5
lab(30,yy+8,'原大 1:1',19,GOLD,'lm'); 
for r,(name,p,sz) in enumerate(drows):
    yyr=yy+8+r*54
    lab(LX-30,yyr+23,name,17,TXT,'rm')
    for j,(k,n,c) in enumerate(diffs):
        sk=L(p+'icon_diff'+k+'.png').resize((46,46),Image.LANCZOS)
        tot=c*46+(c-1)*2
        for q in range(c): S.alpha_composite(sk,(LX+170+j*300-tot//2+q*48,yyr))
S.convert('RGB').save(R+'screenshots/icons_compare_v4.png')
print(S.size)

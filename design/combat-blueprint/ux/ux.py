from PIL import Image, ImageDraw, ImageFont, ImageFilter
import math, random
random.seed(7)
S=2
W,H=1920,1080
SER='/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc'
SAN='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
SANB='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
def f(p,s): return ImageFont.truetype(p,s*S,index=2)  # TC index? check
def X(v): return int(round(v*S))

im=Image.new('RGB',(W*S,H*S),(18,15,13))
d=ImageDraw.Draw(im,'RGBA')

def text(xy,s,font,fill,anchor='la',shadow=True):
    if shadow:
        d.text((X(xy[0])+S,X(xy[1])+S),s,font=font,fill=(0,0,0,170),anchor=anchor)
    d.text((X(xy[0]),X(xy[1])),s,font=font,fill=fill,anchor=anchor)

# ---------- TOP: hall ----------
mid=540
top=Image.new('RGB',(W*S,mid*S))
td=ImageDraw.Draw(top)
for y in range(mid*S):
    t=y/(mid*S)
    c=(int(46+20*t),int(40+16*t),int(40+10*t))
    td.line([(0,y),(W*S,y)],fill=c)
d=ImageDraw.Draw(top,'RGBA')
# stone courses
for i,y in enumerate(range(0,mid-60,42)):
    off=0 if i%2==0 else 45
    for x in range(-50+off,W,90):
        shade=random.randint(-6,6)
        d.rectangle([X(x),X(y),X(x+86),X(y+38)],fill=(70+shade,63+shade,58+shade,90),outline=(30,26,24,120),width=S)
# windows with light
def window(cx):
    d.polygon([(X(cx-70),X(300)),(X(cx-70),X(150))]+[(X(cx-70+70+70*math.cos(math.pi+math.pi*k/20)),X(150-70*math.sin(math.pi*k/20))) for k in range(21)]+[(X(cx+70),X(300))],fill=(22,26,38))
    d.polygon([(X(cx-56),X(296)),(X(cx-56),X(152))]+[(X(cx+56*math.cos(math.pi+math.pi*k/20)),X(152-56*math.sin(math.pi*k/20))) for k in range(21)]+[(X(cx+56),X(296))],fill=(70,92,130))
    for k in range(6):
        yy=160+k*24
        d.line([X(cx-56),X(yy),X(cx+56),X(yy)],fill=(40,50,75),width=X(2))
    d.line([X(cx),X(96),X(cx),X(296)],fill=(40,50,75),width=X(3))
    # light beam
    beam=Image.new('RGBA',top.size,(0,0,0,0)); bd=ImageDraw.Draw(beam)
    bd.polygon([(X(cx-50),X(300)),(X(cx+50),X(300)),(X(cx+220),X(mid)),(X(cx-140),X(mid))],fill=(150,180,230,26))
    beam=beam.filter(ImageFilter.GaussianBlur(X(12)))
    top.paste(Image.alpha_composite(top.convert('RGBA'),beam).convert('RGB'))
for cx in (300,960,1620): window(cx)
d=ImageDraw.Draw(top,'RGBA')
# pillars
for cx in (110,630,1290,1810):
    d.rectangle([X(cx-34),X(0),X(cx+34),X(mid-60)],fill=(62,56,52))
    d.rectangle([X(cx-34),X(0),X(cx-20),X(mid-60)],fill=(82,74,68))
    d.rectangle([X(cx+22),X(0),X(cx+34),X(mid-60)],fill=(44,40,38))
    d.rectangle([X(cx-46),X(mid-90),X(cx+46),X(mid-60)],fill=(74,66,60))
# banners
def banner(cx,col,emblem):
    d.rectangle([X(cx-50),X(40),X(cx+50),X(50)],fill=(120,95,50))
    d.polygon([(X(cx-42),X(50)),(X(cx+42),X(50)),(X(cx+42),X(210)),(X(cx),X(185)),(X(cx-42),X(210))],fill=col)
    d.line([X(cx-34),X(56),X(cx-34),X(196)],fill=(255,255,255,30),width=X(4))
    emblem(cx)
def cross(cx):
    d.rectangle([X(cx-5),X(80),X(cx+5),X(160)],fill=(215,185,110))
    d.rectangle([X(cx-24),X(100),X(cx+24),X(110)],fill=(215,185,110))
def skullish(cx):
    d.polygon([(X(cx),X(85)),(X(cx+26),X(120)),(X(cx),X(160)),(X(cx-26),X(120))],outline=(200,200,210),width=X(3))
banner(470,(110,32,34),cross)
banner(1450,(38,46,92),skullish)
# torches
def torch(cx,cy):
    glow=Image.new('RGBA',top.size,(0,0,0,0)); gd=ImageDraw.Draw(glow)
    gd.ellipse([X(cx-150),X(cy-150),X(cx+150),X(cy+150)],fill=(255,150,60,70))
    glow=glow.filter(ImageFilter.GaussianBlur(X(40)))
    top.paste(Image.alpha_composite(top.convert('RGBA'),glow).convert('RGB'))
    dd=ImageDraw.Draw(top,'RGBA')
    dd.rectangle([X(cx-5),X(cy),X(cx+5),X(cy+60)],fill=(60,42,28))
    dd.polygon([(X(cx-12),X(cy+4)),(X(cx),X(cy-40)),(X(cx+12),X(cy+4))],fill=(255,170,60))
    dd.polygon([(X(cx-6),X(cy+2)),(X(cx),X(cy-24)),(X(cx+6),X(cy+2))],fill=(255,230,150))
    return dd
for cx in (170,690,1230,1750):
    d=torch(cx,150)
d=ImageDraw.Draw(top,'RGBA')
# floor
fy=mid-70
d.rectangle([0,X(fy),W*S,X(mid)],fill=(92,76,58))
for i,x in enumerate(range(-40,W+40,120)):
    d.line([X(x),X(fy),X(x-30),X(mid)],fill=(64,52,40),width=X(2))
d.line([X(0),X(fy+34),X(W),X(fy+34)],fill=(64,52,40),width=X(2))
d.line([X(0),X(fy),X(W),X(fy)],fill=(40,32,26),width=X(3))
d.rectangle([0,X(fy),W*S,X(fy+10)],fill=(255,200,130,18))

# characters: more crafted recruit
def shadow(cx,base,w):
    sh=Image.new('RGBA',top.size,(0,0,0,0)); sd=ImageDraw.Draw(sh)
    sd.ellipse([X(cx-w),X(base-14),X(cx+w),X(base+14)],fill=(0,0,0,120))
    sh=sh.filter(ImageFilter.GaussianBlur(X(6)))
    top.paste(Image.alpha_composite(top.convert('RGBA'),sh).convert('RGB'))

def fighter(cx,base,face,tunic,trim,enemy=False):
    dd=ImageDraw.Draw(top,'RGBA')
    # legs
    dd.polygon([(X(cx-30),X(base-120)),(X(cx-6),X(base-120)),(X(cx-10),X(base-6)),(X(cx-36),X(base-6))],fill=(78,64,50))
    dd.polygon([(X(cx+6),X(base-120)),(X(cx+30),X(base-120)),(X(cx+38),X(base-6)),(X(cx+12),X(base-6))],fill=(70,58,46))
    dd.rectangle([X(cx-38),X(base-14),X(cx-8),X(base)],fill=(45,34,26))
    dd.rectangle([X(cx+10),X(base-14),X(cx+42),X(base)],fill=(45,34,26))
    # torso tunic
    dd.polygon([(X(cx-46),X(base-250)),(X(cx+46),X(base-250)),(X(cx+54),X(base-112)),(X(cx-54),X(base-112))],fill=tunic,outline=(25,20,18),width=X(2))
    # leather vest
    dd.polygon([(X(cx-40),X(base-246)),(X(cx+40),X(base-246)),(X(cx+42),X(base-150)),(X(cx-42),X(base-150))],fill=(92,64,40))
    for yy in range(base-236,base-156,20):
        dd.line([X(cx-30),X(yy),X(cx+30),X(yy+6)],fill=(120,86,54),width=X(2))
    # belt
    dd.rectangle([X(cx-50),X(base-128),X(cx+50),X(base-114)],fill=(52,36,24))
    dd.rectangle([X(cx-8),X(base-130),X(cx+8),X(base-112)],fill=(190,160,80))
    # trim stripe
    dd.line([X(cx),X(base-246),X(cx),X(base-152)],fill=trim,width=X(5))
    # shoulders
    dd.ellipse([X(cx-60),X(base-258),X(cx-24),X(base-222)],fill=(120,118,112),outline=(40,36,34),width=X(2))
    dd.ellipse([X(cx+24),X(base-258),X(cx+60),X(base-222)],fill=(120,118,112),outline=(40,36,34),width=X(2))
    # head with kettle helm / hood
    hy=base-300
    if not enemy:
        dd.ellipse([X(cx-30),X(hy-30),X(cx+30),X(hy+32)],fill=(214,178,146))
        dd.pieslice([X(cx-40),X(hy-48),X(cx+40),X(hy+10)],180,360,fill=(140,138,132),outline=(40,36,34),width=X(2))
        dd.ellipse([X(cx-52),X(hy-8),X(cx+52),X(hy+6)],fill=(150,148,142),outline=(40,36,34),width=X(2))
        dd.ellipse([X(cx+face*8-3),X(hy+2),X(cx+face*8+3),X(hy+8)],fill=(30,25,22))
    else:
        dd.ellipse([X(cx-32),X(hy-34),X(cx+32),X(hy+32)],fill=(60,56,60))
        dd.polygon([(X(cx-30),X(hy-6)),(X(cx+30),X(hy-6)),(X(cx+22),X(hy+34)),(X(cx-22),X(hy+34))],fill=(40,36,40))
        dd.rectangle([X(cx-24),X(hy-2),X(cx+24),X(hy+6)],fill=(20,16,18))
        dd.ellipse([X(cx+face*10-4),X(hy-1),X(cx+face*10+4),X(hy+7)],fill=(230,80,50))
    # shield arm (back side)
    sx=cx-face*72
    dd.line([X(cx-face*40),X(base-225),X(sx),X(base-190)],fill=tunic,width=X(20))
    dd.polygon([(X(sx-34),X(base-230)),(X(sx+34),X(base-230)),(X(sx+32),X(base-160)),(X(sx),X(base-128)),(X(sx-32),X(base-160))],fill=trim,outline=(215,190,120),width=X(3))
    dd.line([X(sx),X(base-226),X(sx),X(base-134)],fill=(215,190,120),width=X(3))
    dd.ellipse([X(sx-7),X(base-190),X(sx+7),X(base-176)],fill=(215,190,120))
    # sword arm
    hx=cx+face*70
    dd.line([X(cx+face*42),X(base-228),X(hx),X(base-196)],fill=tunic,width=X(20))
    dd.ellipse([X(hx-10),X(base-206),X(hx+10),X(base-186)],fill=(200,168,136))
    ang=math.radians(70)
    tipx=hx+face*math.cos(ang)*150; tipy=base-196-math.sin(ang)*150
    dd.line([X(hx),X(base-196),X(tipx),X(tipy)],fill=(215,218,224),width=X(9))
    dd.line([X(hx),X(base-196),X(tipx),X(tipy)],fill=(245,246,250),width=X(3))
    dd.line([X(hx-face*20),X(base-206),X(hx+face*16),X(base-186)],fill=(170,135,60),width=X(7))
    dd.line([X(hx-face*8),X(base-190),X(hx-face*22),X(base-172)],fill=(80,55,35),width=X(7))

base=mid-26
shadow(470,base,110); shadow(1440,base,110)
fighter(470,base,1,(120,100,70),(130,36,36),enemy=False)
fighter(1440,base,-1,(70,64,66),(46,54,100),enemy=True)

im.paste(top,(0,0))
d=ImageDraw.Draw(im,'RGBA')

# vignette
vg=Image.new('L',(W*S,mid*S),0); vd=ImageDraw.Draw(vg)
vd.ellipse([X(-300),X(-200),X(W+300),X(mid+260)],fill=255)
vg=vg.filter(ImageFilter.GaussianBlur(X(120)))
dark=Image.new('RGB',(W*S,mid*S),(8,6,6))
top2=im.crop((0,0,W*S,mid*S))
im.paste(Image.composite(top2,dark,vg),(0,0))
d=ImageDraw.Draw(im,'RGBA')

# ---------- HUD top ----------
GOLD=(206,170,96); GOLDL=(236,210,140); PARCH=(232,220,192)
def panel(x0,y0,x1,y1,fill=(30,24,20,225),border=GOLD,r=10,bw=2):
    d.rounded_rectangle([X(x0),X(y0),X(x1),X(y1)],radius=X(r),fill=fill,outline=border,width=X(bw))
    d.rounded_rectangle([X(x0+4),X(y0+4),X(x1-4),X(y1-4)],radius=X(r-3),outline=(120,96,52,160),width=S)

def bar(x0,y0,x1,y1,frac,col,back=(20,14,12)):
    d.rounded_rectangle([X(x0),X(y0),X(x1),X(y1)],radius=X((y1-y0)/2),fill=back,outline=(90,72,40),width=S)
    if frac>0:
        d.rounded_rectangle([X(x0+2),X(y0+2),X(x0+2+(x1-x0-4)*frac),X(y1-2)],radius=X((y1-y0)/2-1),fill=col)
        d.rounded_rectangle([X(x0+2),X(y0+2),X(x0+2+(x1-x0-4)*frac),X(y0+(y1-y0)/2)],radius=X((y1-y0)/2-1),fill=(255,255,255,35))

# player plate
panel(28,24,430,118)
d.ellipse([X(42),X(36),X(110),X(106)],fill=(70,58,44),outline=GOLD,width=X(2))
d.pieslice([X(56),X(46),X(98),X(86)],180,360,fill=(150,148,142))
d.ellipse([X(62),X(62),X(92),X(94)],fill=(214,178,146))
text((124,34),"新兵",f(SER,28),PARCH)
text((404,44),"職業：未定",f(SAN,18),(190,176,150),anchor="ra")
bar(124,76,404,96,0.8,(168,44,42))
text((264,86),"24/30",f(SANB,16),PARCH,anchor="mm",shadow=False)
# enemy plate
panel(1490,24,1892,118)
d.ellipse([X(1810),X(36),X(1878),X(106)],fill=(50,44,48),outline=GOLD,width=X(2))
d.ellipse([X(1824),X(46),X(1866),X(92)],fill=(60,56,60))
d.rectangle([X(1828),X(66),X(1862),X(72)],fill=(20,16,18))
text((1796,34),"敵人",f(SER,28),PARCH,anchor='ra')

bar(1516,76,1796,96,0.6,(168,44,42))
# turn banner center
d.polygon([(X(820),X(22)),(X(1100),X(22)),(X(1120),X(52)),(X(1100),X(82)),(X(820),X(82)),(X(800),X(52))],fill=(40,30,22),outline=GOLD)
text((960,52),"你的回合 · 擲骰",f(SER,26),GOLDL,anchor='mm')

# body part targets on enemy
parts=[("頭",1440,base-300,1560,base-330),("右手",1360,base-200,1250,base-250),("左手",1522,base-196,1620,base-160),("身體",1440,base-180,1560,base-110),("腳",1448,base-60,1560,base-40)]
for name,px,py,lx,ly in parts:
    sel = name=="右手"
    col=(255,214,110) if sel else (220,200,150)
    d.line([X(px),X(py),X(lx),X(ly)],fill=col+(200,),width=X(2))
    r=16 if sel else 12
    d.ellipse([X(px-r),X(py-r),X(px+r),X(py+r)],outline=col,width=X(3))
    d.ellipse([X(px-4),X(py-4),X(px+4),X(py+4)],fill=col)
    tw=d.textlength(name,font=f(SANB,20))/S
    bx0=lx if lx>px else lx-tw-20
    d.rounded_rectangle([X(bx0),X(ly-17),X(bx0+tw+20),X(ly+17)],radius=X(8),fill=(255,200,90,235) if sel else (28,22,18,220),outline=col,width=X(2))
    text((bx0+10,ly),name,f(SANB,20),(40,26,14) if sel else PARCH,anchor='lm',shadow=False)


# player status chips (buffs / limbs)
panel(28,440,330,520,fill=(26,20,17,215))
text((44,452),"狀態",f(SAN,16),(190,176,150))
for i,(lab,col) in enumerate([("右手 ✓",(90,140,80)),("左手 ✓",(90,140,80)),("腳 ✓",(90,140,80))]):
    x=44+i*92
    d.rounded_rectangle([X(x),X(478),X(x+84),X(508)],radius=X(6),fill=(40,34,28),outline=col,width=X(2))
    text((x+42,493),lab,f(SAN,17),PARCH,anchor='mm',shadow=False)

# ---------- divider ----------
d.rectangle([0,X(mid-6),W*S,X(mid+6)],fill=(60,44,26))
d.line([0,X(mid-6),W*S,X(mid-6)],fill=GOLDL,width=X(2))
d.line([0,X(mid+6),W*S,X(mid+6)],fill=(120,92,48),width=X(2))
d.polygon([(X(960-16),X(mid)),(X(960),X(mid-16)),(X(960+16),X(mid)),(X(960),X(mid+16))],fill=GOLD,outline=(60,44,26))

# ---------- BOTTOM ----------
bot=Image.new('RGB',(W*S,(H-mid)*S),(34,26,20))
bd=ImageDraw.Draw(bot)
for y in range((H-mid)*S):
    t=y/((H-mid)*S)
    bd.line([(0,y),(W*S,y)],fill=(int(40-10*t),int(30-8*t),int(22-6*t)))
# wood planks
for i,y in enumerate(range(0,H-mid,90)):
    bd.line([(0,X(y)),(W*S,X(y))],fill=(24,18,14),width=X(2))
im.paste(bot,(0,X(mid)))
d=ImageDraw.Draw(im,'RGBA')

def section(x0,y0,x1,y1,title,sub=None):
    d.rounded_rectangle([X(x0+6),X(y0+8),X(x1+6),X(y1+8)],radius=X(12),fill=(0,0,0,90))
    panel(x0,y0,x1,y1,fill=(42,32,24,240),r=12)
    # title ribbon
    tw=d.textlength(title,font=f(SER,26))/S
    d.rounded_rectangle([X(x0+18),X(y0-18),X(x0+18+tw+36),X(y0+22)],radius=X(6),fill=(92,30,30),outline=GOLD,width=X(2))
    text((x0+36,y0+2),title,f(SER,26),PARCH,anchor='lm',shadow=False)
    if sub:
        text((x0+18+tw+50,y0+2),sub,f(SAN,17),(190,176,150),anchor='lm')

cw=62
def cell(x,y,c,r,col=(120,98,60)):
    x0=x+c*cw; y0=y+r*cw
    d.rectangle([X(x0),X(y0),X(x0+cw-6),X(y0+cw-6)],fill=(26,20,16),outline=col,width=X(2))
    d.rectangle([X(x0+3),X(y0+3),X(x0+cw-9),X(y0+cw-9)],outline=(60,48,34),width=S)

def icon_sword(x0,y0,x1,y1,vert=False):
    if not vert:
        cy=(y0+y1)/2
        d.polygon([(X(x0+14),X(cy-6)),(X(x1-34),X(cy-6)),(X(x1-16),X(cy)),(X(x1-34),X(cy+6)),(X(x0+14),X(cy+6))],fill=(214,218,226),outline=(90,92,100))
        d.line([X(x0+16),X(cy-2),X(x1-36),X(cy-2)],fill=(250,250,255),width=X(2))
        d.rectangle([X(x0+10),X(cy-16),X(x0+16),X(cy+16)],fill=(190,155,70))
        d.rectangle([X(x0-2),X(cy-4),X(x0+10),X(cy+4)],fill=(90,60,36))
    else:
        cx=(x0+x1)/2
        d.polygon([(X(cx-5),X(y1-18)),(X(cx-5),X(y0+30)),(X(cx),X(y0+14)),(X(cx+5),X(y0+30)),(X(cx+5),X(y1-18))],fill=(214,218,226),outline=(90,92,100))
        d.rectangle([X(cx-14),X(y1-20),X(cx+14),X(y1-14)],fill=(190,155,70))
        d.rectangle([X(cx-3),X(y1-14),X(cx+3),X(y1-2)],fill=(90,60,36))

def item(x,y,c,r,w,h,fill,label,kind,selected=False):
    x0=x+c*cw+3; y0=y+r*cw+3; x1=x+(c+w)*cw-9; y1=y+(r+h)*cw-9
    d.rounded_rectangle([X(x0+3),X(y0+4),X(x1+3),X(y1+4)],radius=X(7),fill=(0,0,0,110))
    d.rounded_rectangle([X(x0),X(y0),X(x1),X(y1)],radius=X(7),fill=fill,outline=(255,220,130) if selected else (176,146,84),width=X(3 if selected else 2))
    d.rounded_rectangle([X(x0+4),X(y0+4),X(x1-4),X(y1-4)],radius=X(5),outline=(255,255,255,28),width=S)
    ix0,iy0,ix1,iy1=x0+6,y0+4,x1-6,y1-22
    cx=(ix0+ix1)/2; cy=(iy0+iy1)/2
    if kind=='sword': icon_sword(ix0,iy0,ix1,iy1)
    elif kind=='dagger': icon_sword(ix0+6,iy0,ix1-6,iy1,vert=True)
    elif kind=='spear':
        d.line([X(ix0+10),X(cy),X(ix1-26),X(cy)],fill=(140,100,60),width=X(5))
        d.polygon([(X(ix1-28),X(cy-8)),(X(ix1-6),X(cy)),(X(ix1-28),X(cy+8))],fill=(214,218,226))
    elif kind=='bow':
        d.arc([X(cx-16),X(iy0+4),X(cx+18),X(iy1-4)],280,80,fill=(170,120,66),width=X(4))
        d.line([X(cx+2),X(iy0+6),X(cx+2),X(iy1-6)],fill=(220,210,180),width=S)
    elif kind=='shield':
        d.polygon([(X(cx-26),X(iy0+6)),(X(cx+26),X(iy0+6)),(X(cx+24),X(cy+14)),(X(cx),X(iy1-4)),(X(cx-24),X(cy+14))],fill=(120,126,136),outline=(210,180,100),width=X(3))
        d.line([X(cx),X(iy0+8),X(cx),X(iy1-8)],fill=(210,180,100),width=X(3))
        d.line([X(cx-22),X(cy-4),X(cx+22),X(cy-4)],fill=(210,180,100),width=X(3))
    elif kind=='potion':
        d.rectangle([X(cx-6),X(iy0+2),X(cx+6),X(iy0+12)],fill=(200,190,160))
        d.polygon([(X(cx-8),X(iy0+12)),(X(cx+8),X(iy0+12)),(X(cx+18),X(cy+6)),(X(cx+14),X(iy1-4)),(X(cx-14),X(iy1-4)),(X(cx-18),X(cy+6))],fill=(180,50,60),outline=(230,200,200))
        d.ellipse([X(cx-8),X(cy+4),X(cx-2),X(cy+10)],fill=(255,200,200,160))
    elif kind=='badge':
        d.ellipse([X(cx-16),X(cy-16),X(cx+16),X(cy+16)],fill=(200,165,70),outline=(250,225,150),width=X(2))
        d.polygon([(X(cx),X(cy-10)),(X(cx+4),X(cy-2)),(X(cx+11),X(cy-1)),(X(cx+5),X(cy+4)),(X(cx+7),X(cy+11)),(X(cx),X(cy+7)),(X(cx-7),X(cy+11)),(X(cx-5),X(cy+4)),(X(cx-11),X(cy-1)),(X(cx-4),X(cy-2))],fill=(90,60,20))
    elif kind=='material':
        for (ox,oy,rr) in [(-14,8,14),(12,10,12),(0,-8,13)]:
            d.ellipse([X(cx+ox-rr),X(cy+oy-rr),X(cx+ox+rr),X(cy+oy+rr)],fill=(110,100,92),outline=(60,54,48),width=X(2))
            d.ellipse([X(cx+ox-rr/2),X(cy+oy-rr/2),X(cx+ox-rr/6),X(cy+oy-rr/6)],fill=(160,150,140))
    elif kind=='class':
        # scroll / emblem
        d.rounded_rectangle([X(cx-22),X(iy0+6),X(cx+22),X(iy1-6)],radius=X(4),fill=(222,204,160),outline=(120,90,50),width=X(2))
        d.polygon([(X(cx-12),X(cy-8)),(X(cx+12),X(cy-8)),(X(cx+12),X(cy+4)),(X(cx),X(cy+12)),(X(cx-12),X(cy+4))],fill=(120,36,36),outline=(190,155,70))
        d.line([X(cx-14),X(iy1-14),X(cx+14),X(iy1-14)],fill=(120,90,50),width=X(2))
    # label strip
    d.rectangle([X(x0+2),X(y1-20),X(x1-2),X(y1-2)],fill=(0,0,0,120))
    text((cx,(y1-20+y1-2)/2),label,f(SANB,16),PARCH,anchor='mm',shadow=False)

# Equipment section
section(28,570,470,1050,"裝備欄","只放武器同職業道具")
ex,ey=70,640
for r in range(5):
    for c in range(5):
        if (r,c) in {(0,4),(4,0)}: continue
        cell(ex,ey,c,r,(150,120,66))
item(ex,ey,0,1,3,1,(78,52,40),"長劍 · 基礎武器",'sword',selected=True)
item(ex,ey,3,2,1,2,(62,58,66),"匕首",'dagger')
item(ex,ey,0,3,2,2,(70,46,60),"職業道具",'class')
text((70,966),"放入職業道具 → 進化成該職業",f(SAN,18),(236,210,140))
text((70,996),"可放武器數量睇職業 · 格數只係例子",f(SAN,16),(170,156,134))

# Backpack section
section(496,570,1190,1050,"背包","比裝備欄大")
bx,by=540,640
missing={(0,9),(0,8),(1,9),(4,0),(4,1)}
for r in range(5):
    for c in range(10):
        if (r,c) in missing: continue
        cell(bx,by,c,r)
item(bx,by,0,0,2,2,(56,66,60),"盾",'shield')
item(bx,by,2,0,1,3,(70,56,40),"弓",'bow')
item(bx,by,3,0,1,2,(62,50,74),"藥水",'potion')
item(bx,by,4,0,1,1,(84,68,36),"徽章",'badge')
item(bx,by,5,0,2,2,(66,58,48),"材料",'material')
item(bx,by,7,1,3,1,(50,60,72),"長槍",'spear')
item(bx,by,3,3,2,1,(62,50,74),"藥水",'potion')
text((540,966),"每件道具有自己嘅形象同佔格",f(SAN,18),(200,186,160))
text((540,996),"格仔形狀只係例子",f(SAN,16),(170,156,134))

# Dice section
section(1216,570,1892,1050,"擲出嘅骰仔","位置暫定")
def die(cx,cy,s,fill,edge,label,angle=0,glyph='sword',glow=False):
    if glow:
        g=Image.new('RGBA',im.size,(0,0,0,0)); gd=ImageDraw.Draw(g)
        gd.rounded_rectangle([X(cx-s/2-10),X(cy-s/2-10),X(cx+s/2+10),X(cy+s/2+10)],radius=X(18),fill=(255,210,110,120))
        g=g.filter(ImageFilter.GaussianBlur(X(14)))
        im.alpha_composite(g) if im.mode=='RGBA' else im.paste(Image.alpha_composite(im.convert('RGBA'),g).convert('RGB'))
    size=X(s+30)
    tile=Image.new('RGBA',(size,size),(0,0,0,0)); td=ImageDraw.Draw(tile)
    o=X(15); ss=X(s)
    td.rounded_rectangle([o+X(4),o+X(6),o+ss+X(4),o+ss+X(6)],radius=X(14),fill=(0,0,0,120))
    td.rounded_rectangle([o,o,o+ss,o+ss],radius=X(14),fill=fill,outline=edge,width=X(3))
    td.rounded_rectangle([o+X(6),o+X(6),o+ss-X(6),o+ss-X(6)],radius=X(10),outline=(255,255,255,40),width=S)
    td.rounded_rectangle([o+X(6),o+ss/2,o+ss-X(6),o+ss-X(6)],radius=X(10),fill=(0,0,0,28))
    m=ss*0.5+o
    if glyph=='sword':
        td.line([m-ss*0.22,m+ss*0.22,m+ss*0.2,m-ss*0.2],fill=(245,240,228),width=X(7))
        td.line([m-ss*0.26,m+ss*0.08,m-ss*0.08,m+ss*0.26],fill=(230,200,120),width=X(5))
    elif glyph=='shield':
        td.polygon([(m-ss*0.22,m-ss*0.22),(m+ss*0.22,m-ss*0.22),(m+ss*0.2,m+ss*0.08),(m,m+ss*0.26),(m-ss*0.2,m+ss*0.08)],fill=(245,240,228),outline=(230,200,120))
    elif glyph=='skill':
        pts=[]
        for k in range(10):
            a=-math.pi/2+k*math.pi/5; rr=ss*0.28 if k%2==0 else ss*0.12
            pts.append((m+rr*math.cos(a),m+rr*math.sin(a)))
        td.polygon(pts,fill=(250,225,150))
    elif glyph=='blank':
        td.ellipse([m-ss*0.08,m-ss*0.08,m+ss*0.08,m+ss*0.08],outline=(200,195,185),width=X(3))
    tile=tile.rotate(angle,resample=Image.BICUBIC,expand=True)
    im.paste(tile,(int(X(cx)-tile.width/2),int(X(cy)-tile.height/2)),tile)
    dd=ImageDraw.Draw(im,'RGBA')
    tw=dd.textlength(label,font=f(SANB,18))/S
    dd.rounded_rectangle([X(cx-tw/2-10),X(cy+s/2+14),X(cx+tw/2+10),X(cy+s/2+42)],radius=X(6),fill=(20,16,13,220),outline=edge,width=S)
    dd.text((X(cx),X(cy+s/2+28)),label,font=f(SANB,18),fill=PARCH,anchor='mm')

d=ImageDraw.Draw(im,'RGBA')
# tray inset
d.rounded_rectangle([X(1240),X(612),X(1868),X(860)],radius=X(10),fill=(24,18,14),outline=(90,70,40),width=X(2))
yy=725
die(1320,yy,104,(176,166,146),(240,232,210),"基礎骰",-7,'sword')
die(1450,yy,104,(176,166,146),(240,232,210),"基礎骰",5,'shield')
die(1580,yy,104,(128,58,48),(240,200,150),"武器骰",-3,'sword',glow=True)
die(1710,yy,104,(52,62,112),(170,185,235),"職業技能骰",8,'skill')
die(1830,yy,104,(176,166,146),(240,232,210),"基礎骰",-11,'blank')
d=ImageDraw.Draw(im,'RGBA')
text((1254,874),"骰面圖示只係示意，實際骰面未定",f(SAN,16),(170,156,134))

# action summary
d.rounded_rectangle([X(1240),X(904),X(1640),X(1028)],radius=X(8),fill=(32,25,20),outline=(110,86,48),width=S)
text((1256,916),"本次行動（示意）",f(SANB,18),GOLDL,shadow=False)
text((1256,946),"目標：敵人右手",f(SAN,18),PARCH,shadow=False)
text((1256,972),"武器、buff 決定骰數同傷害",f(SAN,17),(190,176,150),shadow=False)
text((1256,998),"重擲掣保留與否未定",f(SAN,17),(190,176,150),shadow=False)

def button(x0,y0,x1,y1,label,fill,edge):
    d.rounded_rectangle([X(x0+3),X(y0+4),X(x1+3),X(y1+4)],radius=X(8),fill=(0,0,0,120))
    d.rounded_rectangle([X(x0),X(y0),X(x1),X(y1)],radius=X(8),fill=fill,outline=edge,width=X(2))
    d.line([X(x0+8),X(y0+5),X(x1-8),X(y0+5)],fill=(255,255,255,40),width=X(2))
    text(((x0+x1)/2,(y0+y1)/2),label,f(SER,24),PARCH,anchor='mm',shadow=False)
button(1660,906,1868,960,"重擲一次",(96,62,40),GOLD)
button(1660,974,1868,1028,"確認行動",(54,84,56),GOLD)


out=im.convert('RGB').resize((W,H),Image.LANCZOS)
out.save('combat_ux.png')
print('ok')

from PIL import Image, ImageDraw, ImageFont, ImageFilter
import math, random
S=2; W,H=1920,1080
SER='/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc'
SAN='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
SANB='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
HK=4
def f(p,s): return ImageFont.truetype(p,int(round(s*S)),index=HK)
def X(v): return int(round(v*S))
GOLD=(206,170,96); GOLDL=(236,210,140); PARCH=(232,220,192); MUTED=(190,176,150)

def new_canvas():
    im=Image.new('RGB',(W*S,H*S),(18,15,13))
    return im

def text(d,xy,s,font,fill,anchor='la',shadow=True):
    if shadow:
        d.text((X(xy[0])+S,X(xy[1])+S),s,font=font,fill=(0,0,0,170),anchor=anchor)
    d.text((X(xy[0]),X(xy[1])),s,font=font,fill=fill,anchor=anchor)

def hall(seed=7, floor_y=880, banners=True):
    """Full-screen dark stone hall, same palette as combat UI."""
    random.seed(seed)
    top=Image.new('RGB',(W*S,H*S))
    td=ImageDraw.Draw(top)
    for y in range(H*S):
        t=y/(H*S)
        td.line([(0,y),(W*S,y)],fill=(int(46+16*t),int(40+12*t),int(40+8*t)))
    d=ImageDraw.Draw(top,'RGBA')
    for i,y in enumerate(range(0,floor_y,42)):
        off=0 if i%2==0 else 45
        for x in range(-50+off,W,90):
            shade=random.randint(-6,6)
            d.rectangle([X(x),X(y),X(x+86),X(y+38)],fill=(70+shade,63+shade,58+shade,90),outline=(30,26,24,120),width=S)
    def window(cx):
        nonlocal d
        d.polygon([(X(cx-70),X(330)),(X(cx-70),X(170))]+[(X(cx-70+70+70*math.cos(math.pi+math.pi*k/20)),X(170-70*math.sin(math.pi*k/20))) for k in range(21)]+[(X(cx+70),X(330))],fill=(22,26,38))
        d.polygon([(X(cx-56),X(326)),(X(cx-56),X(172))]+[(X(cx+56*math.cos(math.pi+math.pi*k/20)),X(172-56*math.sin(math.pi*k/20))) for k in range(21)]+[(X(cx+56),X(326))],fill=(70,92,130))
        for k in range(7):
            yy=180+k*22
            d.line([X(cx-56),X(yy),X(cx+56),X(yy)],fill=(40,50,75),width=X(2))
        d.line([X(cx),X(116),X(cx),X(326)],fill=(40,50,75),width=X(3))
        beam=Image.new('RGBA',top.size,(0,0,0,0)); bd=ImageDraw.Draw(beam)
        bd.polygon([(X(cx-50),X(330)),(X(cx+50),X(330)),(X(cx+260),X(floor_y)),(X(cx-170),X(floor_y))],fill=(150,180,230,24))
        beam=beam.filter(ImageFilter.GaussianBlur(X(14)))
        top.paste(Image.alpha_composite(top.convert('RGBA'),beam).convert('RGB'))
        d=ImageDraw.Draw(top,'RGBA')
    for cx in (300,960,1620): window(cx)
    for cx in (110,630,1290,1810):
        d.rectangle([X(cx-34),X(0),X(cx+34),X(floor_y)],fill=(62,56,52))
        d.rectangle([X(cx-34),X(0),X(cx-20),X(floor_y)],fill=(82,74,68))
        d.rectangle([X(cx+22),X(0),X(cx+34),X(floor_y)],fill=(44,40,38))
        d.rectangle([X(cx-46),X(floor_y-34),X(cx+46),X(floor_y)],fill=(74,66,60))
    if banners:
        def banner(cx,col):
            d.rectangle([X(cx-50),X(60),X(cx+50),X(70)],fill=(120,95,50))
            d.polygon([(X(cx-42),X(70)),(X(cx+42),X(70)),(X(cx+42),X(250)),(X(cx),X(222)),(X(cx-42),X(250))],fill=col)
            d.line([X(cx-34),X(76),X(cx-34),X(226)],fill=(255,255,255,30),width=X(4))
            d.rectangle([X(cx-5),X(105),X(cx+5),X(185)],fill=(215,185,110))
            d.rectangle([X(cx-24),X(125),X(cx+24),X(135)],fill=(215,185,110))
        banner(470,(110,32,34)); banner(1450,(110,32,34))
    def torch(cx,cy):
        glow=Image.new('RGBA',top.size,(0,0,0,0)); gd=ImageDraw.Draw(glow)
        gd.ellipse([X(cx-170),X(cy-170),X(cx+170),X(cy+170)],fill=(255,150,60,75))
        glow=glow.filter(ImageFilter.GaussianBlur(X(45)))
        top.paste(Image.alpha_composite(top.convert('RGBA'),glow).convert('RGB'))
        dd=ImageDraw.Draw(top,'RGBA')
        dd.rectangle([X(cx-5),X(cy),X(cx+5),X(cy+60)],fill=(60,42,28))
        dd.polygon([(X(cx-12),X(cy+4)),(X(cx),X(cy-40)),(X(cx+12),X(cy+4))],fill=(255,170,60))
        dd.polygon([(X(cx-6),X(cy+2)),(X(cx),X(cy-24)),(X(cx+6),X(cy+2))],fill=(255,230,150))
    for cx in (170,690,1230,1750): torch(cx,170)
    d=ImageDraw.Draw(top,'RGBA')
    d.rectangle([0,X(floor_y),W*S,X(H)],fill=(92,76,58))
    for x in range(-40,W+40,120):
        d.line([X(x),X(floor_y),X(x-60),X(H)],fill=(64,52,40),width=X(2))
    d.line([X(0),X(floor_y+60),X(W),X(floor_y+60)],fill=(64,52,40),width=X(2))
    d.line([X(0),X(floor_y+130),X(W),X(floor_y+130)],fill=(64,52,40),width=X(2))
    d.line([X(0),X(floor_y),X(W),X(floor_y)],fill=(40,32,26),width=X(3))
    d.rectangle([0,X(floor_y),W*S,X(floor_y+10)],fill=(255,200,130,18))
    # vignette
    vg=Image.new('L',(W*S,H*S),0); vd=ImageDraw.Draw(vg)
    vd.ellipse([X(-350),X(-250),X(W+350),X(H+350)],fill=255)
    vg=vg.filter(ImageFilter.GaussianBlur(X(160)))
    dark=Image.new('RGB',(W*S,H*S),(8,6,6))
    return Image.composite(top,dark,vg)

def panel(d,x0,y0,x1,y1,fill=(30,24,20,230),border=GOLD,r=12,bw=2):
    d.rounded_rectangle([X(x0),X(y0),X(x1),X(y1)],radius=X(r),fill=fill,outline=border,width=X(bw))
    d.rounded_rectangle([X(x0+5),X(y0+5),X(x1-5),X(y1-5)],radius=X(max(1,r-4)),outline=(120,96,52,170),width=S)

def shadow_rect(im,x0,y0,x1,y1,a=150,blur=14,off=10):
    sh=Image.new('RGBA',im.size,(0,0,0,0)); sd=ImageDraw.Draw(sh)
    sd.rounded_rectangle([X(x0+off),X(y0+off+3),X(x1+off),X(y1+off+3)],radius=X(14),fill=(0,0,0,a))
    sh=sh.filter(ImageFilter.GaussianBlur(X(blur)))
    im.paste(Image.alpha_composite(im.convert('RGBA'),sh).convert('RGB'))

def button(im,d,x0,y0,x1,y1,label,fill,edge=GOLD,size=30,tcol=PARCH,bw=2):
    d.rounded_rectangle([X(x0+4),X(y0+5),X(x1+4),X(y1+5)],radius=X(10),fill=(0,0,0,130))
    d.rounded_rectangle([X(x0),X(y0),X(x1),X(y1)],radius=X(10),fill=fill,outline=edge,width=X(bw))
    d.rounded_rectangle([X(x0+5),X(y0+5),X(x1-5),X(y1-5)],radius=X(7),outline=(255,230,170,50),width=S)
    d.line([X(x0+12),X(y0+7),X(x1-12),X(y0+7)],fill=(255,255,255,40),width=X(2))
    text(d,((x0+x1)/2,(y0+y1)/2),label,f(SER,size),tcol,anchor='mm',shadow=True)

def tag(d,x,y,label,anchor='lm'):
    """small 建議 / 未定 tag"""
    fnt=f(SANB,16)
    tw=d.textlength(label,font=fnt)/S
    if anchor=='lm': x0=x
    elif anchor=='mm': x0=x-tw/2-10
    else: x0=x-tw-20
    d.rounded_rectangle([X(x0),X(y-14),X(x0+tw+20),X(y+14)],radius=X(5),fill=(60,48,30,235),outline=(170,140,80),width=S)
    text(d,(x0+10,y),label,fnt,GOLDL,anchor='lm',shadow=False)
    return x0+tw+20

def diamond(d,cx,cy,r,fill=GOLD):
    d.polygon([(X(cx-r),X(cy)),(X(cx),X(cy-r*0.7)),(X(cx+r),X(cy)),(X(cx),X(cy+r*0.7))],fill=fill)

def ornament_line(d,x0,x1,y,gap_cx=None):
    d.line([X(x0),X(y),X(x1),X(y)],fill=GOLD,width=X(2))
    diamond(d,x0,y,7); diamond(d,x1,y,7)

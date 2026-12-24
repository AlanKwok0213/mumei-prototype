from PIL import Image, ImageDraw, ImageFont, ImageFilter
import math
SER='/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc'
SAN='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
SANB='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
IDX=3
def F(p,s): return ImageFont.truetype(p,s,index=IDX)
GOLD=(206,170,96); GOLDL=(236,210,140); PARCH=(232,220,192); MUTED=(196,182,154)
KEEP_COL=(120,200,120); SEL_COL=(255,214,90)
BASIC=((184,174,152),(240,232,210)); WEAPON=((128,58,48),(240,200,150)); CLASS=((52,62,112),(170,185,235))
TYPE_COL={'basic':BASIC,'weapon':WEAPON,'class':CLASS}

def new_canvas():
    global im,d
    im=Image.open('base.png').convert('RGB')
    ov=Image.new('RGBA',im.size,(0,0,0,0)); od=ImageDraw.Draw(ov)
    od.rectangle([0,548,1920,1080],fill=(0,0,0,95))
    im=Image.alpha_composite(im.convert('RGBA'),ov).convert('RGB')
    d=ImageDraw.Draw(im,'RGBA')

def shadow(x0,y0,x1,y1,a=190,blur=16,off=10):
    global d
    sh=Image.new('RGBA',im.size,(0,0,0,0)); sd=ImageDraw.Draw(sh)
    sd.rounded_rectangle([x0+off,y0+off+2,x1+off,y1+off+2],radius=14,fill=(0,0,0,a))
    sh=sh.filter(ImageFilter.GaussianBlur(blur))
    im.paste(Image.alpha_composite(im.convert('RGBA'),sh).convert('RGB'))
    d=ImageDraw.Draw(im,'RGBA')

def popup(x0,y0,x1,y1,title,right=None):
    shadow(x0,y0,x1,y1)
    d.rounded_rectangle([x0,y0,x1,y1],radius=10,fill=(58,42,28),outline=GOLDL,width=3)
    d.rounded_rectangle([x0+6,y0+6,x1-6,y1-6],radius=7,outline=(140,108,58),width=1)
    d.rectangle([x0+6,y0+6,x1-6,y0+54],fill=(92,30,30))
    d.line([x0+6,y0+54,x1-6,y0+54],fill=GOLD,width=2)
    d.text((x0+22,y0+30),title,font=F(SER,26),fill=PARCH,anchor='lm')
    cxx,cyy=x1-28,y0+30
    d.ellipse([cxx-14,cyy-14,cxx+14,cyy+14],fill=(40,26,20),outline=GOLD,width=2)
    d.line([cxx-6,cyy-6,cxx+6,cyy+6],fill=PARCH,width=2)
    d.line([cxx-6,cyy+6,cxx+6,cyy-6],fill=PARCH,width=2)
    if right:
        d.text((cxx-30,y0+30),right,font=F(SAN,19),fill=(220,200,160),anchor='rm')
    for (px,py) in [(x0+12,y0+12),(x1-12,y0+12),(x0+12,y1-12),(x1-12,y1-12)]:
        d.ellipse([px-3,py-3,px+3,py+3],fill=GOLD)

def zone(x0,y0,x1,y1,fill,border,bw=2):
    d.rounded_rectangle([x0,y0,x1,y1],radius=8,fill=fill,outline=border,width=bw)

def button(x0,y0,x1,y1,label,fill,edge=GOLD,fs=22,tcol=PARCH,disabled=False):
    if disabled:
        fill=(52,46,40); edge=(110,96,70); tcol=(140,130,115)
    d.rounded_rectangle([x0+3,y0+4,x1+3,y1+4],radius=8,fill=(0,0,0,120))
    d.rounded_rectangle([x0,y0,x1,y1],radius=8,fill=fill,outline=edge,width=2)
    if not disabled:
        d.line([x0+8,y0+5,x1-8,y0+5],fill=(255,255,255,40),width=2)
    d.text(((x0+x1)/2,(y0+y1)/2),label,font=F(SER,fs),fill=tcol,anchor='mm')

def tag(cx,top,text,edge,fs=15,fill=(20,16,13,230),tcol=PARCH):
    f=F(SANB,fs); tw=d.textlength(text,font=f)
    d.rounded_rectangle([cx-tw/2-8,top,cx+tw/2+8,top+fs+9],radius=5,fill=fill,outline=edge,width=1)
    d.text((cx,top+(fs+9)/2),text,font=f,fill=tcol,anchor='mm')
    return tw+16

# ---------- glyphs drawn on a die ----------
W=(246,240,226); GOLDG=(232,202,122)
def glyph(td,g,m,s):
    u=s/100.0
    def P(x,y): return (m+x*u, m+y*u)
    if g=='sword':
        td.line([P(-22,22),P(20,-20)],fill=W,width=int(7*u)+1)
        td.line([P(-26,8),P(-8,26)],fill=GOLDG,width=int(5*u)+1)
        td.polygon([P(20,-20),P(28,-28),P(24,-16)],fill=W)
    elif g=='shield':
        td.polygon([P(-22,-22),P(22,-22),P(20,8),P(0,26),P(-20,8)],fill=W,outline=GOLDG,width=2)
        td.line([P(0,-20),P(0,22)],fill=(120,110,96),width=int(3*u))
    elif g=='heal':
        td.rounded_rectangle([P(-8,-26),P(8,26)],radius=3,fill=(236,120,110),outline=W,width=2)
        td.rounded_rectangle([P(-26,-8),P(26,8)],radius=3,fill=(236,120,110),outline=W,width=2)
        td.rectangle([P(-6,-6),P(6,6)],fill=(236,120,110))
    elif g=='heavy':
        td.line([P(-20,22),P(14,-14)],fill=W,width=int(6*u)+1)
        td.line([P(-24,9),P(-8,25)],fill=GOLDG,width=int(4*u)+1)
        td.polygon([P(6,-24),P(26,-24),P(26,-4),P(16,-14)],fill=(200,205,214),outline=W)
    elif g=='thrust':
        td.polygon([P(-8,16),P(22,-22),P(4,20)],fill=W)
        td.line([P(-14,8),P(8,26)],fill=GOLDG,width=int(4*u)+1)
        td.line([P(-8,18),P(-20,30)],fill=(150,100,60),width=int(5*u))
        for k in range(3):
            td.line([P(26,-6+k*9),P(34,-10+k*9)],fill=GOLDG,width=2)
    elif g=='blank':
        td.ellipse([P(-8,-8),P(8,8)],outline=(210,205,195),width=int(3*u)+1)
    elif g=='skill':
        pts=[]
        for k in range(10):
            a=-math.pi/2+k*math.pi/5; rr=(28 if k%2==0 else 12)*u
            pts.append((m+rr*math.cos(a),m+rr*math.sin(a)))
        td.polygon(pts,fill=(250,225,150))
    elif g=='banner':
        td.line([P(-16,-28),P(-16,28)],fill=(170,130,80),width=int(4*u)+1)
        td.polygon([P(-14,-26),P(24,-20),P(16,-8),P(24,4),P(-14,-2)],fill=(220,80,70),outline=GOLDG)

def die(cx,cy,s,typ,g,angle=0,state=None,num=None,alpha=255):
    global d
    fl,eg=TYPE_COL[typ]
    size=int(s+40)
    tile=Image.new('RGBA',(size,size),(0,0,0,0)); td=ImageDraw.Draw(tile)
    o=20; ss=s
    td.rounded_rectangle([o+4,o+6,o+ss+4,o+ss+6],radius=int(s*0.16),fill=(0,0,0,130))
    td.rounded_rectangle([o,o,o+ss,o+ss],radius=int(s*0.16),fill=fl,outline=eg,width=3)
    td.rounded_rectangle([o+6,o+6,o+ss-6,o+ss-6],radius=int(s*0.11),outline=(255,255,255,40),width=1)
    glyph(td,g,ss*0.5+o,ss)
    if state=='keep':
        td.rounded_rectangle([o-5,o-5,o+ss+5,o+ss+5],radius=int(s*0.2),outline=KEEP_COL+(255,),width=4)
    elif state=='sel':
        td.rounded_rectangle([o-6,o-6,o+ss+6,o+ss+6],radius=int(s*0.2),outline=SEL_COL+(255,),width=5)
    elif state=='used':
        td.rounded_rectangle([o,o,o+ss,o+ss],radius=int(s*0.16),fill=(20,16,12,150))
    tile=tile.rotate(angle,resample=Image.BICUBIC,expand=True)
    im.paste(tile,(int(cx-tile.width/2),int(cy-tile.height/2)),tile)
    d=ImageDraw.Draw(im,'RGBA')
    if num is not None:
        r=12
        nx,ny=cx-s/2-2,cy-s/2-2
        d.ellipse([nx-r,ny-r,nx+r,ny+r],fill=SEL_COL,outline=(60,40,10),width=2)
        d.text((nx,ny+1),str(num),font=F(SANB,15),fill=(40,26,10),anchor='mm')

def mini_die(cx,cy,s,typ,g):
    die(cx,cy,s,typ,g,0)

def legend(x,y,fs=16):
    for typ,name in [('basic',"基礎骰"),('weapon',"武器骰"),('class',"職業技能骰")]:
        fl,eg=TYPE_COL[typ]
        d.rounded_rectangle([x,y-11,x+22,y+11],radius=4,fill=fl,outline=eg,width=2)
        d.text((x+30,y),name,font=F(SAN,fs),fill=PARCH,anchor='lm')
        x+=d.textlength(name,font=F(SAN,fs))+58
    return x

def text(x,y,t,font,fill,anchor='lm'):
    d.text((x,y),t,font=font,fill=fill,anchor=anchor)

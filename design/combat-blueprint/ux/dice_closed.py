from PIL import Image, ImageDraw, ImageFont, ImageFilter
import math
SER='/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc'
SAN='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
SANB='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
def F(p,s): return ImageFont.truetype(p,s,index=2)
GOLD=(206,170,96); GOLDL=(236,210,140); PARCH=(232,220,192)
src=Image.open('combat_ux.png').convert('RGB')
im=src.copy()
d=ImageDraw.Draw(im,'RGBA')
# clean bottom background
for y in range(548,1080):
    t=(y-548)/(1080-548)
    d.line([(0,y),(1920,y)],fill=(int(40-10*t),int(30-8*t),int(22-6*t)))
for y in range(548,1080,90):
    d.line([(0,y),(1920,y)],fill=(24,18,14),width=2)
# divider
d.rectangle([0,534,1920,546],fill=(60,44,26))
d.line([0,534,1920,534],fill=GOLDL,width=2)
d.line([0,546,1920,546],fill=(120,92,48),width=2)
d.polygon([(944,540),(960,524),(976,540),(960,556)],fill=GOLD,outline=(60,44,26))

def panel(x0,y0,x1,y1,fill=(42,32,24,240),border=GOLD,r=12,bw=2):
    d.rounded_rectangle([x0,y0,x1,y1],radius=r,fill=fill,outline=border,width=bw)
    d.rounded_rectangle([x0+4,y0+4,x1-4,y1-4],radius=max(1,r-3),outline=(120,96,52,160),width=1)
def shadow(x0,y0,x1,y1,a=150,blur=12,off=12):
    global d
    sh=Image.new('RGBA',im.size,(0,0,0,0)); sd=ImageDraw.Draw(sh)
    sd.rounded_rectangle([x0+off,y0+off+2,x1+off,y1+off+2],radius=14,fill=(0,0,0,a))
    sh=sh.filter(ImageFilter.GaussianBlur(blur))
    im.paste(Image.alpha_composite(im.convert('RGBA'),sh).convert('RGB'))
    d=ImageDraw.Draw(im,'RGBA')
def ribbon(x,y,title,sub=None):
    tw=d.textlength(title,font=F(SER,26))
    d.rounded_rectangle([x,y-18,x+tw+36,y+22],radius=6,fill=(92,30,30),outline=GOLD,width=2)
    d.text((x+18,y+2),title,font=F(SER,26),fill=PARCH,anchor='lm')
    if sub: d.text((x+tw+56,y+2),sub,font=F(SAN,17),fill=(190,176,150),anchor='lm')

cw=74
def cell(x,y,c,r,col=(120,98,60)):
    x0=x+c*cw; y0=y+r*cw
    d.rectangle([x0,y0,x0+cw-6,y0+cw-6],fill=(26,20,16),outline=col,width=2)
    d.rectangle([x0+3,y0+3,x0+cw-9,y0+cw-9],outline=(60,48,34),width=1)

def icon(kind,ix0,iy0,ix1,iy1):
    cx=(ix0+ix1)/2; cy=(iy0+iy1)/2
    if kind=='sword':
        d.polygon([(ix0+14,cy-6),(ix1-34,cy-6),(ix1-16,cy),(ix1-34,cy+6),(ix0+14,cy+6)],fill=(214,218,226),outline=(90,92,100))
        d.rectangle([ix0+10,cy-16,ix0+16,cy+16],fill=(190,155,70))
        d.rectangle([ix0-2,cy-4,ix0+10,cy+4],fill=(90,60,36))
    elif kind=='dagger':
        d.polygon([(cx-5,iy1-18),(cx-5,iy0+22),(cx,iy0+8),(cx+5,iy0+22),(cx+5,iy1-18)],fill=(214,218,226),outline=(90,92,100))
        d.rectangle([cx-14,iy1-20,cx+14,iy1-14],fill=(190,155,70))
        d.rectangle([cx-3,iy1-14,cx+3,iy1-2],fill=(90,60,36))
    elif kind=='spear':
        d.line([ix0+10,cy,ix1-26,cy],fill=(140,100,60),width=5)
        d.polygon([(ix1-28,cy-8),(ix1-6,cy),(ix1-28,cy+8)],fill=(214,218,226))
    elif kind=='bow':
        d.arc([cx-16,iy0+4,cx+18,iy1-4],280,80,fill=(170,120,66),width=4)
        d.line([cx+2,iy0+6,cx+2,iy1-6],fill=(220,210,180),width=1)
    elif kind=='shield':
        d.polygon([(cx-26,iy0+6),(cx+26,iy0+6),(cx+24,cy+14),(cx,iy1-4),(cx-24,cy+14)],fill=(120,126,136),outline=(210,180,100),width=3)
        d.line([cx,iy0+8,cx,iy1-8],fill=(210,180,100),width=3)
        d.line([cx-22,cy-4,cx+22,cy-4],fill=(210,180,100),width=3)
    elif kind=='potion':
        d.rectangle([cx-6,iy0+2,cx+6,iy0+12],fill=(200,190,160))
        d.polygon([(cx-8,iy0+12),(cx+8,iy0+12),(cx+18,cy+6),(cx+14,iy1-4),(cx-14,iy1-4),(cx-18,cy+6)],fill=(180,50,60),outline=(230,200,200))
    elif kind=='badge':
        d.ellipse([cx-16,cy-16,cx+16,cy+16],fill=(200,165,70),outline=(250,225,150),width=2)
        pts=[]
        for k in range(10):
            a=-math.pi/2+k*math.pi/5; rr=11 if k%2==0 else 5
            pts.append((cx+rr*math.cos(a),cy+rr*math.sin(a)))
        d.polygon(pts,fill=(90,60,20))
    elif kind=='material':
        for (ox,oy,rr) in [(-14,8,14),(12,10,12),(0,-8,13)]:
            d.ellipse([cx+ox-rr,cy+oy-rr,cx+ox+rr,cy+oy+rr],fill=(110,100,92),outline=(60,54,48),width=2)
    elif kind=='class':
        d.rounded_rectangle([cx-22,iy0+6,cx+22,iy1-6],radius=4,fill=(222,204,160),outline=(120,90,50),width=2)
        d.polygon([(cx-12,cy-8),(cx+12,cy-8),(cx+12,cy+4),(cx,cy+12),(cx-12,cy+4)],fill=(120,36,36),outline=(190,155,70))

def item(x,y,c,r,w,h,fill,label,kind,selected=False,dim=False):
    x0=x+c*cw+3; y0=y+r*cw+3; x1=x+(c+w)*cw-9; y1=y+(r+h)*cw-9
    d.rounded_rectangle([x0+3,y0+4,x1+3,y1+4],radius=7,fill=(0,0,0,110))
    d.rounded_rectangle([x0,y0,x1,y1],radius=7,fill=fill,outline=(255,220,130) if selected else (176,146,84),width=3 if selected else 2)
    icon(kind,x0+6,y0+4,x1-6,y1-22)
    d.rectangle([x0+2,y1-20,x1-2,y1-2],fill=(0,0,0,120))
    fs=16 if d.textlength(label,font=F(SANB,16))<= (x1-x0-6) else 13
    d.text(((x0+x1)/2,(y1-20+y1-2)/2),label,font=F(SANB,fs),fill=PARCH,anchor='mm')
    return (x0,y0,x1,y1)

# panels
shadow(28,570,640,1050,110,10,6); panel(28,570,640,1050); ribbon(46,570,"裝備欄")
ex,ey=98,640
for r in range(5):
    for c in range(6):
        if (r,c) in {(0,5),(4,0)}: continue
        cell(ex,ey,c,r,(150,120,66))
item(ex,ey,0,1,3,1,(78,52,40),"長劍",'sword')
item(ex,ey,4,1,1,2,(62,58,66),"匕首",'dagger')
cls_box=item(ex,ey,1,3,2,2,(70,46,60),"職業道具",'class',selected=True)

shadow(664,570,1892,1050,110,10,6); panel(664,570,1892,1050); ribbon(682,570,"背包")
bx,by=724,640
missing={(0,13),(0,12),(1,13),(4,0)}
for r in range(5):
    for c in range(14):
        if (r,c) in missing: continue
        cell(bx,by,c,r)
item(bx,by,0,0,2,2,(56,66,60),"盾",'shield')
item(bx,by,2,0,1,3,(70,56,40),"弓",'bow')
item(bx,by,3,0,1,2,(62,50,74),"藥水",'potion')
item(bx,by,4,0,1,1,(84,68,36),"徽章",'badge')
item(bx,by,5,0,2,2,(66,58,48),"材料",'material')
item(bx,by,9,0,3,1,(50,60,72),"長槍",'spear')
item(bx,by,12,1,2,2,(70,46,60),"職業道具",'class')
item(bx,by,3,3,2,1,(62,50,74),"藥水",'potion')
item(bx,by,7,3,2,2,(56,66,60),"盾",'shield',selected=True)

def die(cx,cy,s,fill,edge,angle=0,glyph='sword',label=None):
    global d
    size=int(s+30)
    tile=Image.new('RGBA',(size,size),(0,0,0,0)); td=ImageDraw.Draw(tile)
    o=15; ss=s
    td.rounded_rectangle([o+4,o+6,o+ss+4,o+ss+6],radius=14,fill=(0,0,0,120))
    td.rounded_rectangle([o,o,o+ss,o+ss],radius=14,fill=fill,outline=edge,width=3)
    td.rounded_rectangle([o+6,o+6,o+ss-6,o+ss-6],radius=10,outline=(255,255,255,40),width=1)
    m=ss*0.5+o
    if glyph=='sword':
        td.line([m-ss*0.22,m+ss*0.22,m+ss*0.2,m-ss*0.2],fill=(245,240,228),width=7)
        td.line([m-ss*0.26,m+ss*0.08,m-ss*0.08,m+ss*0.26],fill=(230,200,120),width=5)
    elif glyph=='shield':
        td.polygon([(m-ss*0.22,m-ss*0.22),(m+ss*0.22,m-ss*0.22),(m+ss*0.2,m+ss*0.08),(m,m+ss*0.26),(m-ss*0.2,m+ss*0.08)],fill=(245,240,228),outline=(230,200,120))
    elif glyph=='skill':
        pts=[]
        for k in range(10):
            a=-math.pi/2+k*math.pi/5; rr=ss*0.28 if k%2==0 else ss*0.12
            pts.append((m+rr*math.cos(a),m+rr*math.sin(a)))
        td.polygon(pts,fill=(250,225,150))
    elif glyph=='blank':
        td.ellipse([m-ss*0.08,m-ss*0.08,m+ss*0.08,m+ss*0.08],outline=(200,195,185),width=3)
    tile=tile.rotate(angle,resample=Image.BICUBIC,expand=True)
    im.paste(tile,(int(cx-tile.width/2),int(cy-tile.height/2)),tile)
    d=ImageDraw.Draw(im,'RGBA')
    if label:
        tw=d.textlength(label,font=F(SANB,17))
        d.rounded_rectangle([cx-tw/2-9,cy+s/2+12,cx+tw/2+9,cy+s/2+38],radius=6,fill=(20,16,13,220),outline=edge,width=1)
        d.text((cx,cy+s/2+25),label,font=F(SANB,17),fill=PARCH,anchor='mm')

def button(x0,y0,x1,y1,label,fill,edge=GOLD,fs=22):
    d.rounded_rectangle([x0+3,y0+4,x1+3,y1+4],radius=8,fill=(0,0,0,120))
    d.rounded_rectangle([x0,y0,x1,y1],radius=8,fill=fill,outline=edge,width=2)
    d.line([x0+8,y0+5,x1-8,y0+5],fill=(255,255,255,40),width=2)
    d.text(((x0+x1)/2,(y0+y1)/2),label,font=F(SER,fs),fill=PARCH,anchor='mm')


im.save('combat_ux_dice_closed.png')
print('ok')

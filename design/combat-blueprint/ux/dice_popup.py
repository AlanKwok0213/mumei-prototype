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

# dim overlay to focus popups slightly? keep light
ov=Image.new('RGBA',im.size,(0,0,0,0)); od=ImageDraw.Draw(ov)
od.rectangle([0,548,1920,1080],fill=(0,0,0,70))
im.paste(Image.alpha_composite(im.convert('RGBA'),ov).convert('RGB'))
d=ImageDraw.Draw(im,'RGBA')

def popup(x0,y0,x1,y1,title):
    shadow(x0,y0,x1,y1,190,16,10)
    # parchment
    d.rounded_rectangle([x0,y0,x1,y1],radius=10,fill=(58,42,28),outline=GOLDL,width=3)
    d.rounded_rectangle([x0+6,y0+6,x1-6,y1-6],radius=7,outline=(140,108,58),width=1)
    d.rectangle([x0+6,y0+6,x1-6,y0+50],fill=(92,30,30))
    d.line([x0+6,y0+50,x1-6,y0+50],fill=GOLD,width=2)
    d.text((x0+20,y0+28),title,font=F(SER,24),fill=PARCH,anchor='lm')
    # close
    cxx,cyy=x1-28,y0+28
    d.ellipse([cxx-14,cyy-14,cxx+14,cyy+14],fill=(40,26,20),outline=GOLD,width=2)
    d.line([cxx-6,cyy-6,cxx+6,cyy+6],fill=PARCH,width=2)
    d.line([cxx-6,cyy+6,cxx+6,cyy-6],fill=PARCH,width=2)
    for (px,py) in [(x0+12,y0+12),(x1-12,y0+12),(x0+12,y1-12),(x1-12,y1-12)]:
        d.ellipse([px-3,py-3,px+3,py+3],fill=GOLD)

def tail(points,fill=(58,42,28)):
    d.polygon(points,fill=fill,outline=GOLDL)


# Dice roll popup, centred over the bottom half
px0,py0,px1,py1=470,590,1450,1040
popup(px0,py0,px1,py1,"擲骰結果")
dice=[((176,166,146),(240,232,210),'sword',"基礎骰",-6),
      ((176,166,146),(240,232,210),'shield',"基礎骰",5),
      ((128,58,48),(240,200,150),'sword',"武器骰",-3),
      ((52,62,112),(170,185,235),'skill',"職業技能骰",7),
      ((176,166,146),(240,232,210),'blank',"基礎骰",-4)]
for i,(fl,eg,g,lab,ang) in enumerate(dice):
    die(px0+130+i*180,py0+170,104,fl,eg,ang,g,lab)
d.text(((px0+px1)/2,py0+290),"撳任何一粒骰仔，可以睇佢嘅六個骰面",font=F(SAN,18),fill=(200,186,160),anchor='mm')
d.line([px0+30,py0+318,px1-30,py0+318],fill=(120,96,52),width=1)
# legend
lx=px0+36; ly=py0+346
for (fl,eg,name) in [((176,166,146),(240,232,210),"基礎骰"),((128,58,48),(240,200,150),"武器骰"),((52,62,112),(170,185,235),"職業技能骰")]:
    d.rounded_rectangle([lx,ly-12,lx+24,ly+12],radius=5,fill=fl,outline=eg,width=2)
    d.text((lx+34,ly),name,font=F(SAN,17),fill=PARCH,anchor='lm')
    lx+=d.textlength(name,font=F(SAN,17))+70
button(px1-430,py1-72,px1-240,py1-20,"重擲一次",(60,50,42),fs=22)
button(px1-220,py1-72,px1-30,py1-20,"確認行動",(120,80,36),fs=22)

im.save('combat_ux_dice_popup.png')
print('ok')

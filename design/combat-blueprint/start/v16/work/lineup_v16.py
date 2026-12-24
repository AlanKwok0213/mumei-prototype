
from PIL import Image, ImageDraw, ImageFont
ROOT='/workspace/mumei-combat-blueprint/start'
C=ROOT+'/v16/chars'
FONT='/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc'
def font(sz): return ImageFont.truetype(FONT, sz, index=3)
names={'jp':'char_v16_japanese','eu':'char_v16_european','cn':'char_v16_chinese'}
BG=(232,222,196); INK=(60,40,25); GOLD=(150,120,70)
hood={'jp':'藍色布頭套','eu':'卡其色布頭套','cn':'黃色布頭套'}
labels={'jp':'日本　·　起始：木刀','eu':'歐洲　·　起始：木棍','cn':'中國　·　起始：木杖'}

def headcrop(path, frac=0.27):
    c=Image.open(path).convert('RGBA')
    bb=c.getbbox(); c=c.crop(bb)
    h=int(c.height*frac)
    top=c.crop((0,0,c.width,h))
    b2=top.getbbox(); return top.crop(b2)

def circle(canvas,d,hc,cx,cy,D):
    sc=min((D-40)/hc.width,(D-40)/hc.height)
    hc=hc.resize((int(hc.width*sc),int(hc.height*sc)),Image.LANCZOS)
    d.ellipse((cx-D//2,cy-D//2,cx+D//2,cy+D//2),fill=(222,210,182),outline=GOLD,width=4)
    m=Image.new('L',(D,D),0); ImageDraw.Draw(m).ellipse((3,3,D-4,D-4),fill=255)
    tmp=Image.new('RGBA',(D,D),(0,0,0,0)); tmp.paste(hc,((D-hc.width)//2,(D-hc.height)//2),hc)
    canvas.paste(tmp,(cx-D//2,cy-D//2),Image.composite(tmp.getchannel('A'),Image.new('L',(D,D),0),m))

# ---------- lineup ----------
LW,LH=1920,1560
lin=Image.new('RGB',(LW,LH),BG)
d=ImageDraw.Draw(lin)
d.text((LW//2,60),'《無銘之途》起始平民角色 v16',font=font(52),fill=INK,anchor='mm')
d.text((LW//2,112),'布頭套拉起 · 黑面具白眼 · 頭套顏色配合服裝',font=font(32),fill=(110,85,55),anchor='mm')
target_h=880
for i,k in enumerate(['jp','eu','cn']):
    im=Image.open(C+'/'+names[k]+'.png').convert('RGBA')
    bb=im.getbbox()
    # scale by visible height so the three are comparable
    sc=target_h/(bb[3]-bb[1])
    im=im.resize((int(round(im.width*sc)),int(round(im.height*sc))),Image.LANCZOS)
    cx=LW//6*(2*i+1)
    lin.paste(im,(cx-im.width//2,145-int(round(bb[1]*sc))),im)
    d.text((cx,1068),labels[k],font=font(42),fill=INK,anchor='mm')
d.line((120,1110,LW-120,1110),fill=GOLD,width=2)
d.text((LW//2,1140),'頭部特寫',font=font(34),fill=INK,anchor='mm')
for i,k in enumerate(['jp','eu','cn']):
    hc=headcrop(C+'/'+names[k]+'.png')
    cx=LW//6*(2*i+1)-(50 if k=='cn' else 0); cy=1335
    circle(lin,d,hc,cx,cy,330)
    if k=='cn':
        d.text((LW-30,cy-20),'中國',font=font(38),fill=INK,anchor='rm')
        d.text((LW-30,cy+30),hood[k],font=font(28),fill=(110,85,55),anchor='rm')
    else:
        d.text((cx+330//2+18,cy-20),{'jp':'日本','eu':'歐洲','cn':'中國'}[k],font=font(38),fill=INK,anchor='lm')
        d.text((cx+330//2+18,cy+30),hood[k],font=font(28),fill=(110,85,55),anchor='lm')
lin.save(C+'/chars_v16_lineup.png')

# ---------- heads comparison ----------
HW,HH=1800,1560
labs=['日本','歐洲','中國']
h=Image.new('RGB',(HW,HH),BG)
d=ImageDraw.Draw(h)
d.text((HW//2,60),'《無銘之途》頭部比較：v13 頭套 · v15 無頭套 · v16 頭套白眼',font=font(50),fill=INK,anchor='mm')
cols=[470,990,1510]
rows_y=[380,820,1260]
rowlab=[('v13','布頭套 · 黑面具無眼'),('v15','無頭套 · 黑面具白眼'),('v16','布頭套 · 黑面具白眼')]
paths=lambda k:[f'{ROOT}/v13/chars/char_v13_{k}.png', f'{ROOT}/v15/chars/char_v15_{k}.png', f'{C}/char_v16_{k}.png']
for r in range(3):
    d.text((40,rows_y[r]-30),rowlab[r][0],font=font(44),fill=INK,anchor='lm')
    d.text((40,rows_y[r]+25),rowlab[r][1],font=font(24),fill=(110,85,55),anchor='lm')
for i,k in enumerate(['japanese','european','chinese']):
    for r,p in enumerate(paths(k)):
        hc=headcrop(p,0.27)
        circle(h,d,hc,cols[i],rows_y[r],380)
    d.text((cols[i],1510),labs[i]+'　·　'+hood[['jp','eu','cn'][i]],font=font(34),fill=INK,anchor='mm')
h.save(C+'/chars_v16_heads.png')
print('ok')

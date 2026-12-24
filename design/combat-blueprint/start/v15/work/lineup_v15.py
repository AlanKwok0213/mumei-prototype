from PIL import Image, ImageDraw, ImageFont
ROOT='/workspace/mumei-combat-blueprint/start'
C=ROOT+'/v15/chars'
FONT='/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc'
def font(sz): return ImageFont.truetype(FONT, sz, index=3)
names={'jp':'char_v15_japanese','eu':'char_v15_european','cn':'char_v15_chinese'}
BG=(232,222,196); INK=(60,40,25); GOLD=(150,120,70)
hair={'jp':'日式丁髷（向前折）','eu':'歐式散亂短髮（無髻）','cn':'中式束髻'}
labels={'jp':'日本　·　起始：木刀','eu':'歐洲　·　起始：木棍','cn':'中國　·　起始：木杖'}

def headcrop(path, frac=0.27):
    c=Image.open(path).convert('RGBA')
    bb=c.getbbox(); c=c.crop(bb)
    h=int(c.height*frac)
    top=c.crop((0,0,c.width,h))
    b2=top.getbbox(); return top.crop(b2)

# ---------- lineup ----------
LW,LH=1920,1560
lin=Image.new('RGB',(LW,LH),BG)
d=ImageDraw.Draw(lin)
d.text((LW//2,60),'《無銘之途》起始平民角色 v15',font=font(52),fill=INK,anchor='mm')
d.text((LW//2,112),'無頭套 · 黑面具白眼 · 按出身區分髮型',font=font(32),fill=(110,85,55),anchor='mm')
target_h=880
for i,k in enumerate(['jp','eu','cn']):
    im=Image.open(C+'/'+names[k]+'.png').convert('RGBA')
    sc=target_h/im.height
    im=im.resize((int(round(im.width*sc)),target_h),Image.LANCZOS)
    cx=LW//6*(2*i+1)
    lin.paste(im,(cx-im.width//2,145),im)
    d.text((cx,1068),labels[k],font=font(42),fill=INK,anchor='mm')
# head close-ups
d.line((120,1110,LW-120,1110),fill=GOLD,width=2)
d.text((LW//2,1140),'頭部特寫',font=font(34),fill=INK,anchor='mm')
for i,k in enumerate(['jp','eu','cn']):
    hc=headcrop(C+'/'+names[k]+'.png')
    D=330
    sc=min((D-30)/hc.width,(D-30)/hc.height)
    hc=hc.resize((int(hc.width*sc),int(hc.height*sc)),Image.LANCZOS)
    cx=LW//6*(2*i+1); cy=1335
    d.ellipse((cx-D//2,cy-D//2,cx+D//2,cy+D//2),fill=(222,210,182),outline=GOLD,width=4)
    m=Image.new('L',(D,D),0); ImageDraw.Draw(m).ellipse((3,3,D-4,D-4),fill=255)
    tmp=Image.new('RGBA',(D,D),(0,0,0,0)); tmp.paste(hc,((D-hc.width)//2,(D-hc.height)//2),hc)
    lin.paste(tmp,(cx-D//2,cy-D//2),Image.composite(tmp.getchannel('A'),Image.new('L',(D,D),0),m))
    d.text((cx+D//2+30,cy-20),{'jp':'日本','eu':'歐洲','cn':'中國'}[k],font=font(38),fill=INK,anchor='lm')
    d.text((cx+D//2+30,cy+30),hair[k],font=font(28),fill=(110,85,55),anchor='lm')
lin.save(C+'/chars_v15_lineup.png')

# ---------- heads close-up sheet ----------
HW,HH=1800,1180
labs=['日本','歐洲','中國']
h=Image.new('RGB',(HW,HH),BG)
d=ImageDraw.Draw(h)
d.text((HW//2,60),'《無銘之途》v15　頭部特寫：黑面具白眼',font=font(52),fill=INK,anchor='mm')
cols=[300,900,1500]
rows_y=[420,880]
d.text((cols[0],rows_y[0]-215),'v14',font=font(40),fill=INK,anchor='mm')
d.text((cols[0],rows_y[1]-215),'v15',font=font(40),fill=INK,anchor='mm')
for i,k in enumerate(['japanese','european','chinese']):
    kk=['jp','eu','cn'][i]
    for r,(path) in enumerate([f'{ROOT}/v14/chars/char_v14_{k}.png', f'{C}/char_v15_{k}.png']):
        hc=headcrop(path, 0.27)
        D=380; cy=rows_y[r]; cx=cols[i]
        sc=min((D-40)/hc.width,(D-40)/hc.height)
        hc=hc.resize((int(hc.width*sc),int(hc.height*sc)),Image.LANCZOS)
        d.ellipse((cx-D//2,cy-D//2,cx+D//2,cy+D//2),fill=(222,210,182),outline=GOLD,width=4)
        m=Image.new('L',(D,D),0); ImageDraw.Draw(m).ellipse((3,3,D-4,D-4),fill=255)
        tmp=Image.new('RGBA',(D,D),(0,0,0,0)); tmp.paste(hc,((D-hc.width)//2,(D-hc.height)//2),hc)
        h.paste(tmp,(cx-D//2,cy-D//2),Image.composite(tmp.getchannel('A'),Image.new('L',(D,D),0),m))
    d.text((cols[i],1130),labs[i]+'　·　'+hair[kk],font=font(34),fill=INK,anchor='mm')
h.save(C+'/chars_v15_heads.png')
print('ok')

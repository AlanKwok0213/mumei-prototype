
from PIL import Image, ImageDraw, ImageFont
ROOT='/workspace/mumei-combat-blueprint/start'
FONT='/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc'
def font(sz): return ImageFont.truetype(FONT, sz, index=3)
Wc,Hc=2200,1560
im=Image.new('RGB',(Wc,Hc),(232,222,196))
d=ImageDraw.Draw(im)
d.text((Wc//2,60),'《無銘之途》起始平民角色　風格比較',font=font(54),fill=(60,40,25),anchor='mm')
cols=[(60,250,1060),(1140,250,Hc-120)]  # left, top, bottom for rows
# row backgrounds panels
d.rounded_rectangle((40,130,1100,840),radius=18,fill=(236,228,206),outline=(150,120,70),width=3)
d.rounded_rectangle((40,870,1100,1520),radius=18,fill=(236,228,206),outline=(150,120,70),width=3)
d.rounded_rectangle((1130,130,2160,1520),radius=18,fill=(30,32,40),outline=(170,135,75),width=4)
d.text((570,175),'v12 舊版（平面、白面具、無頭套）',font=font(40),fill=(60,40,25),anchor='mm')
d.text((570,915),'v13 新版（動漫風、黑面具、布頭套）',font=font(40),fill=(60,40,25),anchor='mm')
d.text((1645,180),'標題頁騎士（風格參考）',font=font(40),fill=(235,220,180),anchor='mm')
def put(path, box, label=None, lab_fill=(60,40,25)):
    x0,y0,x1,y1=box
    c=Image.open(path).convert('RGBA')
    bb=c.getbbox() if c.mode=='RGBA' else None
    if bb: c=c.crop(bb)
    sc=min((x1-x0)/c.width,(y1-y0)/c.height)
    c=c.resize((int(c.width*sc),int(c.height*sc)),Image.LANCZOS)
    im.paste(c,(int((x0+x1)/2-c.width/2),int(y1-c.height)),c)
    if label: d.text(((x0+x1)/2,y1+35),label,font=font(34),fill=lab_fill,anchor='mm')
labs=['日本','歐洲','中國']
for i,k in enumerate(['japanese','european','chinese']):
    x0=60+i*345
    put(f'{ROOT}/v12/chars/char_uo_{k}.png',(x0,215,x0+330,770),labs[i])
    put(f'{ROOT}/v13/chars/char_v13_{k}.png',(x0,955,x0+330,1450),labs[i])
kn=Image.open(f'{ROOT}/v13/work/title_knight_crop.png').convert('RGB')
sc=min(980/kn.width,1260/kn.height)
kn=kn.resize((int(kn.width*sc),int(kn.height*sc)),Image.LANCZOS)
im.paste(kn,(int(1645-kn.width/2),int(230)))
im.save(f'{ROOT}/v13/chars/chars_v13_comparison.png')
print(kn.size)

import sys; sys.path.insert(0,'.')
from recruit import *
from common import *

im=hall(floor_y=880)
# darken centre a little behind the title for contrast
dk=Image.new('RGBA',im.size,(0,0,0,0)); dd=ImageDraw.Draw(dk)
dd.ellipse([X(460),X(60),X(1460),X(1000)],fill=(0,0,0,90))
dk=dk.filter(ImageFilter.GaussianBlur(X(120)))
im.paste(Image.alpha_composite(im.convert('RGBA'),dk).convert('RGB'))
d=ImageDraw.Draw(im,'RGBA')

# ---- title plaque
shadow_rect(im,560,150,1360,470,a=170,blur=24,off=14)
d=ImageDraw.Draw(im,'RGBA')
panel(d,560,150,1360,470,fill=(28,22,18,225),border=GOLD,r=16,bw=3)
# corner diamonds
for (cx,cy) in ((560,150),(1360,150),(560,470),(1360,470)):
    diamond(d,cx,cy,12,GOLDL)
text(d,(960,300),"無銘之途",f(SER,150),GOLDL,anchor='mm')
ornament_line(d,660,1260,425)

# ---- menu
bx0,bx1=740,1180
button(im,d,bx0,560,bx1,660,"開始遊戲",(112,40,36),edge=GOLDL,size=46,bw=3)
d=ImageDraw.Draw(im,'RGBA')
button(im,d,bx0+30,700,bx1-30,782,"繼續",(52,40,30),edge=GOLD,size=34)
d=ImageDraw.Draw(im,'RGBA')
tag(d,bx1-10,741,"建議")
button(im,d,bx0+30,812,bx1-30,894,"設定",(52,40,30),edge=GOLD,size=34)
d=ImageDraw.Draw(im,'RGBA')
tag(d,bx1-10,853,"建議")


im.convert('RGB').resize((W,H),Image.LANCZOS).save('01_title_start.png')
print('saved')

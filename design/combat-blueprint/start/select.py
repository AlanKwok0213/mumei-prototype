import sys; sys.path.insert(0,'.')
from recruit import *
from common import *

im=hall(floor_y=900)
d=ImageDraw.Draw(im,'RGBA')

# ---- header banner
hx0,hy0,hx1,hy1=700,34,1220,116
d.polygon([(X(hx0),X(hy0)),(X(hx1),X(hy0)),(X(hx1+26),X((hy0+hy1)/2)),(X(hx1),X(hy1)),(X(hx0),X(hy1)),(X(hx0-26),X((hy0+hy1)/2))],fill=(40,30,22,240),outline=GOLD)
text(d,(960,75),"選擇角色",f(SER,44),GOLDL,anchor='mm')

cards=[
  dict(label="新兵一", weapon="sword", head="kettle", tunic=(112,92,66), wname="基礎武器：長劍", sel=True),
  dict(label="新兵二", weapon="spear", head="cap", tunic=(96,100,78), wname="基礎武器：長矛", sel=False),
  dict(label="新兵三", weapon="bow", head="hood", tunic=(120,100,72), wname="基礎武器：短弓", sel=False),
]
cw=480; gap=60
x_start=(1920-(cw*3+gap*2))/2
top,bot=190,880
for i,c in enumerate(cards):
    x0=x_start+i*(cw+gap); x1=x0+cw
    cx=(x0+x1)/2
    if c['sel']:
        gl=Image.new('RGBA',im.size,(0,0,0,0)); gd=ImageDraw.Draw(gl)
        gd.rounded_rectangle([X(x0-10),X(top-10),X(x1+10),X(bot+10)],radius=X(20),outline=(255,210,120,200),width=X(10))
        gl=gl.filter(ImageFilter.GaussianBlur(X(12)))
        im.paste(Image.alpha_composite(im.convert('RGBA'),gl).convert('RGB'))
    shadow_rect(im,x0,top,x1,bot,a=160,blur=18,off=10)
    d=ImageDraw.Draw(im,'RGBA')
    panel(d,x0,top,x1,bot,fill=(30,24,20,215),border=GOLDL if c['sel'] else GOLD,r=14,bw=4 if c['sel'] else 2)
    # name plate
    nw=250
    d.rounded_rectangle([X(cx-nw/2),X(top+22),X(cx+nw/2),X(top+86)],radius=X(6),fill=(92,30,30),outline=GOLD,width=X(2))
    text(d,(cx,top+54),c['label'],f(SER,36),PARCH,anchor='mm')
    tag(d,x1-22,top+54,"名字未定",anchor='rm')
    # recruit
    recruit(im,cx,bot-128,530,c['weapon'],c['head'],c['tunic'])
    d=ImageDraw.Draw(im,'RGBA')
    # weapon label
    d.line([X(x0+40),X(bot-118),X(x1-40),X(bot-118)],fill=(120,96,52,200),width=S)
    text(d,(cx,bot-86),c['wname'],f(SAN,26),PARCH,anchor='mm',shadow=False)
    tag(d,cx+ d.textlength(c['wname'],font=f(SAN,26))/S/2 + 14, bot-86, "建議")
    if c['sel']:
        text(d,(cx,bot-40),"已選擇",f(SER,26),GOLDL,anchor='mm')
    else:
        text(d,(cx,bot-40),"撳一下選擇",f(SAN,22),MUTED,anchor='mm',shadow=False)

# ---- bottom actions
button(im,d,90,940,300,1022,"返回",(52,40,30),edge=GOLD,size=32)
d=ImageDraw.Draw(im,'RGBA')
tag(d,314,981,"建議")
button(im,d,1400,930,1800,1030,"出發",(112,40,36),edge=GOLDL,size=46,bw=3)
d=ImageDraw.Draw(im,'RGBA')
tag(d,1386,980,"建議",anchor='rm')
text(d,(960,980),"出發後進入世界地圖",f(SAN,24),PARCH,anchor='mm')

im.convert('RGB').resize((W,H),Image.LANCZOS).save('02_character_select.png')
print('saved')

import sys
sys.path.insert(0, '/workspace/mumei-combat-blueprint/start')
from common import *

im = hall(floor_y=900)
d = ImageDraw.Draw(im, 'RGBA')

hx0, hy0, hx1, hy1 = 700, 34, 1220, 116
d.polygon([(X(hx0), X(hy0)), (X(hx1), X(hy0)), (X(hx1+26), X((hy0+hy1)/2)), (X(hx1), X(hy1)), (X(hx0), X(hy1)), (X(hx0-26), X((hy0+hy1)/2))], fill=(40,30,22,240), outline=GOLD)
text(d, (960, 75), "選擇角色", f(SER, 44), GOLDL, anchor='mm')

cards = [
    dict(label="角色一", cloth="日本古式平民裝", weapon="新手武器：木刀", art="v2/poorstart_japanese_clean.png", sel=True),
    dict(label="角色二", cloth="歐洲古式平民裝", weapon="新手武器：木棍", art="v2/poorstart_european_clean.png", sel=False),
    dict(label="角色三", cloth="中國古式平民裝", weapon="新手武器：木杖", art="v2/poorstart_chinese_clean.png", sel=False),
]
cw = 480
gap = 60
x_start = (1920 - (cw*3 + gap*2)) / 2
top, bot = 168, 868
for i, c in enumerate(cards):
    x0 = x_start + i*(cw+gap)
    x1 = x0 + cw
    cx = (x0 + x1) / 2
    if c['sel']:
        gl = Image.new('RGBA', im.size, (0,0,0,0))
        gd = ImageDraw.Draw(gl)
        gd.rounded_rectangle([X(x0-10), X(top-10), X(x1+10), X(bot+10)], radius=X(20), outline=(255,210,120,200), width=X(10))
        gl = gl.filter(ImageFilter.GaussianBlur(X(12)))
        im.paste(Image.alpha_composite(im.convert('RGBA'), gl).convert('RGB'))
    shadow_rect(im, x0, top, x1, bot, a=160, blur=18, off=10)
    d = ImageDraw.Draw(im, 'RGBA')
    panel(d, x0, top, x1, bot, fill=(30,24,20,215), border=GOLDL if c['sel'] else GOLD, r=14, bw=4 if c['sel'] else 2)

    nw = 220
    d.rounded_rectangle([X(cx-nw/2), X(top+18), X(cx+nw/2), X(top+78)], radius=X(6), fill=(92,30,30), outline=GOLD, width=X(2))
    text(d, (cx, top+48), c['label'], f(SER, 34), PARCH, anchor='mm')
    tag(d, x1-18, top+48, "名字未定", anchor='rm')

    art = Image.open(c['art']).convert('RGBA')
    target_h = 500 * S
    scale = target_h / art.height
    art = art.resize((max(1, int(art.width*scale)), target_h), Image.LANCZOS)
    # keep inside card
    max_w = (cw - 36) * S
    if art.width > max_w:
        s2 = max_w / art.width
        art = art.resize((int(art.width*s2), int(art.height*s2)), Image.LANCZOS)
    feet = bot - 132
    px = int(X(cx) - art.width/2)
    py = int(X(feet) - art.height)
    base = im.convert('RGBA')
    base.alpha_composite(art, (px, py))
    im = base.convert('RGB')
    d = ImageDraw.Draw(im, 'RGBA')

    d.line([X(x0+36), X(bot-118), X(x1-36), X(bot-118)], fill=(120,96,52,200), width=S)
    text(d, (cx, bot-88), c['cloth'], f(SAN, 24), PARCH, anchor='mm', shadow=False)
    text(d, (cx, bot-54), c['weapon'], f(SAN, 24), GOLDL, anchor='mm', shadow=False)
    tag(d, x1-18, bot-54, "建議", anchor='rm')
    if c['sel']:
        text(d, (cx, bot-22), "已選擇", f(SER, 22), GOLDL, anchor='mm')
    else:
        text(d, (cx, bot-22), "撳一下選擇", f(SAN, 20), MUTED, anchor='mm', shadow=False)

button(im, d, 90, 940, 300, 1022, "返回", (52,40,30), edge=GOLD, size=32)
d = ImageDraw.Draw(im, 'RGBA')
tag(d, 314, 981, "建議")
button(im, d, 1400, 930, 1800, 1030, "下一步", (112,40,36), edge=GOLDL, size=44, bw=3)
d = ImageDraw.Draw(im, 'RGBA')
text(d, (960, 980), "揀好角色後，進入開局設定", f(SAN, 24), PARCH, anchor='mm')

im.convert('RGB').resize((W, H), Image.LANCZOS).save('v2/02_character_select_v2.png')
print('saved select')

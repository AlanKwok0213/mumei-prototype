import sys
sys.path.insert(0, '/workspace/mumei-combat-blueprint/start')
from common import *

im = hall(floor_y=900)
d = ImageDraw.Draw(im, 'RGBA')

hx0, hy0, hx1, hy1 = 700, 34, 1220, 116
d.polygon([(X(hx0), X(hy0)), (X(hx1), X(hy0)), (X(hx1+26), X((hy0+hy1)/2)), (X(hx1), X(hy1)), (X(hx0), X(hy1)), (X(hx0-26), X((hy0+hy1)/2))], fill=(40,30,22,240), outline=GOLD)
text(d, (960, 75), "開局設定", f(SER, 44), GOLDL, anchor='mm')

# left: chosen character
lx0, ly0, lx1, ly1 = 90, 160, 700, 880
shadow_rect(im, lx0, ly0, lx1, ly1, a=160, blur=18, off=10)
d = ImageDraw.Draw(im, 'RGBA')
panel(d, lx0, ly0, lx1, ly1, fill=(30,24,20,215), border=GOLDL, r=14, bw=3)
cx = (lx0+lx1)/2
nw = 220
d.rounded_rectangle([X(cx-nw/2), X(ly0+22), X(cx+nw/2), X(ly0+84)], radius=X(6), fill=(92,30,30), outline=GOLD, width=X(2))
text(d, (cx, ly0+53), "角色一", f(SER, 34), PARCH, anchor='mm')
tag(d, lx1-20, ly0+53, "名字未定", anchor='rm')

art = Image.open('v2/poorstart_japanese_clean.png').convert('RGBA')
target_h = 500 * S
scale = target_h / art.height
art = art.resize((max(1, int(art.width*scale)), target_h), Image.LANCZOS)
feet = ly1 - 110
base = im.convert('RGBA')
base.alpha_composite(art, (int(X(cx) - art.width/2), int(X(feet) - art.height)))
im = base.convert('RGB')
d = ImageDraw.Draw(im, 'RGBA')
d.line([X(lx0+40), X(ly1-96), X(lx1-40), X(ly1-96)], fill=(120,96,52,200), width=S)
text(d, (cx, ly1-64), "日本古式平民裝", f(SAN, 26), PARCH, anchor='mm', shadow=False)
text(d, (cx, ly1-30), "新手武器：木刀", f(SAN, 26), GOLDL, anchor='mm', shadow=False)

# right: setup choices, flag options not drawn
rx0, ry0, rx1, ry1 = 760, 160, 1830, 880
shadow_rect(im, rx0, ry0, rx1, ry1, a=160, blur=18, off=10)
d = ImageDraw.Draw(im, 'RGBA')
panel(d, rx0, ry0, rx1, ry1, fill=(30,24,20,215), border=GOLD, r=14, bw=2)
text(d, (rx0+40, ry0+48), "出發前要選好", f(SER, 32), GOLDL, anchor='lm')
tag(d, rx1-28, ry0+48, "建議", anchor='rm')
text(d, (rx0+40, ry0+96), "參考《騎馬與砍殺》，開局設定一次過揀好。", f(SAN, 22), MUTED, anchor='lm', shadow=False)

rows = [
    ("玩家旗", "旗的款式由地圖設計準備，之後接入"),
    ("玩家圖示", "圖示選項由地圖設計準備，之後接入"),
    ("旗色", "旗色選項由地圖設計準備，之後接入"),
]
ry = ry0 + 150
for title, note in rows:
    d.rounded_rectangle([X(rx0+36), X(ry), X(rx1-36), X(ry+168)], radius=X(10), fill=(22,18,16,230), outline=(120,96,52), width=X(2))
    text(d, (rx0+64, ry+52), title, f(SER, 32), PARCH, anchor='lm')
    tag(d, rx0+64 + d.textlength(title, font=f(SER, 32))/S + 16, ry+52, "待接入")
    text(d, (rx0+64, ry+112), note, f(SAN, 24), MUTED, anchor='lm', shadow=False)
    # empty choice slots, no invented flag art
    slot_w, slot_h = 92, 72
    sx = rx1 - 70 - slot_w*3 - 16*2
    for k in range(3):
        x = sx + k*(slot_w+16)
        d.rounded_rectangle([X(x), X(ry+48), X(x+slot_w), X(ry+48+slot_h)], radius=X(8), outline=(150,124,72,200), width=X(2))
        text(d, (x+slot_w/2, ry+48+slot_h/2), "？", f(SER, 28), (150,124,72), anchor='mm', shadow=False)
    ry += 196

button(im, d, 90, 940, 300, 1022, "返回", (52,40,30), edge=GOLD, size=32)
d = ImageDraw.Draw(im, 'RGBA')
button(im, d, 1400, 930, 1800, 1030, "出發", (112,40,36), edge=GOLDL, size=46, bw=3)
d = ImageDraw.Draw(im, 'RGBA')
text(d, (960, 980), "全部選好先進入世界地圖", f(SAN, 24), PARCH, anchor='mm')

im.convert('RGB').resize((W, H), Image.LANCZOS).save('v2/03_start_setup_v2.png')
print('saved setup')

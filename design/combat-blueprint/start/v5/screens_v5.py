import sys
sys.path.insert(0, '/workspace/mumei-combat-blueprint/start')
from common import *
import numpy as np

BG = Image.open('gothic_hall_bg.jpg').convert('RGB').resize((W*S, H*S), Image.LANCZOS)

def backdrop(dark=70):
    im = BG.copy()
    shade = Image.new('RGBA', im.size, (8, 6, 8, dark))
    im = Image.alpha_composite(im.convert('RGBA'), shade).convert('RGB')
    return im

def texture_fill(im, x0, y0, x1, y1, base=(42, 32, 26), r=16):
    """Stone/cloth textured panel interior."""
    w = X(x1-x0); h = X(y1-y0)
    rng = np.random.default_rng(3)
    noise = rng.normal(0, 10, (h, w))
    # subtle cloth weave
    yy, xx = np.mgrid[0:h, 0:w]
    weave = 6*np.sin(xx/7.0) + 5*np.sin(yy/9.0)
    tex = np.zeros((h, w, 3), dtype=np.float32)
    for i, c in enumerate(base):
        tex[:,:,i] = c + noise + weave
    tex = np.clip(tex, 0, 255).astype(np.uint8)
    patch = Image.fromarray(tex, 'RGB')
    mask = Image.new('L', (w, h), 0)
    md = ImageDraw.Draw(mask)
    md.rounded_rectangle([0, 0, w-1, h-1], radius=X(r), fill=235)
    im.paste(patch, (X(x0), X(y0)), mask)

def ornate_frame(d, x0, y0, x1, y1, selected=False, r=10):
    iron = (28, 24, 22)
    bronze = (168, 132, 74) if not selected else (214, 176, 104)
    bronze_d = (92, 70, 40)
    # thick aged metal outer band
    d.rounded_rectangle([X(x0-6), X(y0-6), X(x1+6), X(y1+6)], radius=X(r+4), outline=iron, width=X(10))
    d.rounded_rectangle([X(x0), X(y0), X(x1), X(y1)], radius=X(r), outline=bronze, width=X(4 if selected else 3))
    d.rounded_rectangle([X(x0+7), X(y0+7), X(x1-7), X(y1-7)], radius=X(max(2, r-4)), outline=bronze_d, width=X(2))
    # rivets along edges
    def rivet(cx, cy):
        d.ellipse([X(cx-3.2), X(cy-3.2), X(cx+3.2), X(cy+3.2)], fill=(196, 164, 96), outline=(60, 46, 28))
    for t in range(1, 6):
        fx = x0 + (x1-x0) * t / 6
        rivet(fx, y0)
        rivet(fx, y1)
    for t in range(1, 5):
        fy = y0 + (y1-y0) * t / 5
        rivet(x0, fy)
        rivet(x1, fy)
    # carved stone corner blocks
    for cx, cy, sx, sy in (
        (x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)
    ):
        d.polygon([
            (X(cx - sx*8), X(cy - sy*8)),
            (X(cx + sx*28), X(cy - sy*8)),
            (X(cx + sx*28), X(cy + sy*8)),
            (X(cx + sx*8), X(cy + sy*8)),
            (X(cx + sx*8), X(cy + sy*28)),
            (X(cx - sx*8), X(cy + sy*28)),
        ], fill=(48, 42, 38), outline=bronze)
        diamond(d, cx + sx*8, cy + sy*8, 7, bronze)

def glow_behind(im, x0, y0, x1, y1, color=(255, 196, 96, 150)):
    gl = Image.new('RGBA', im.size, (0,0,0,0))
    gd = ImageDraw.Draw(gl)
    gd.rounded_rectangle([X(x0), X(y0), X(x1), X(y1)], radius=X(22), fill=color)
    gl = gl.filter(ImageFilter.GaussianBlur(X(22)))
    return Image.alpha_composite(im.convert('RGBA'), gl).convert('RGB')

def paste_char(im, path, cx, feet, height):
    art = Image.open(path).convert('RGBA')
    scale = (height * S) / art.height
    art = art.resize((max(1, int(art.width*scale)), int(height*S)), Image.LANCZOS)
    # rim light
    alpha = art.split()[-1]
    rim = Image.new('RGBA', art.size, (255, 186, 110, 0))
    rim.putalpha(alpha.point(lambda a: int(a*0.55)))
    glow = Image.new('RGBA', im.size, (0,0,0,0))
    gx = int(X(cx) - art.width/2)
    gy = int(X(feet) - art.height)
    glow.paste(rim, (gx- X(6), gy), rim)
    glow = glow.filter(ImageFilter.GaussianBlur(X(10)))
    base = Image.alpha_composite(im.convert('RGBA'), glow)
    base.alpha_composite(art, (gx, gy))
    return base.convert('RGB')

def nameplate(d, cx, y, label):
    nw = 210
    d.rounded_rectangle([X(cx-nw/2), X(y-28), X(cx+nw/2), X(y+28)], radius=X(6), fill=(104, 34, 32), outline=GOLDL, width=X(2))
    d.polygon([(X(cx-nw/2), X(y-28)), (X(cx-nw/2-16), X(y)), (X(cx-nw/2), X(y+28))], fill=(78, 24, 24), outline=GOLD)
    d.polygon([(X(cx+nw/2), X(y-28)), (X(cx+nw/2+16), X(y)), (X(cx+nw/2), X(y+28))], fill=(78, 24, 24), outline=GOLD)
    text(d, (cx, y), label, f(SER, 32), PARCH, anchor='mm')

# ---------------- title ----------------
im = backdrop(18)
im = paste_char(im, 'poorstart_back_clean.png', 430, 1010, 760)
d = ImageDraw.Draw(im, 'RGBA')

# title plaque right
shadow_rect(im, 860, 150, 1760, 470, a=180, blur=26, off=12)
d = ImageDraw.Draw(im, 'RGBA')
texture_fill(im, 860, 150, 1760, 470, base=(22, 18, 16), r=16)
d = ImageDraw.Draw(im, 'RGBA')
ornate_frame(d, 860, 150, 1760, 470, selected=True, r=16)
text(d, (1310, 300), "無銘之途", f(SER, 140), GOLDL, anchor='mm')
ornament_line(d, 980, 1640, 420)

bx0, bx1 = 1060, 1560
button(im, d, bx0, 560, bx1, 662, "開始遊戲", (124, 42, 36), edge=GOLDL, size=46, bw=3)
d = ImageDraw.Draw(im, 'RGBA')
button(im, d, bx0+36, 700, bx1-36, 784, "繼續", (58, 42, 30), edge=GOLD, size=34)
d = ImageDraw.Draw(im, 'RGBA')
tag(d, bx1-16, 742, "建議", anchor='rm')
button(im, d, bx0+36, 812, bx1-36, 896, "設定", (58, 42, 30), edge=GOLD, size=34)
d = ImageDraw.Draw(im, 'RGBA')
tag(d, bx1-16, 854, "建議", anchor='rm')
im.convert('RGB').resize((W, H), Image.LANCZOS).save('01_title_start_v4.png')
print('title')

# ---------------- character select ----------------
im = backdrop(55)
d = ImageDraw.Draw(im, 'RGBA')
# header
hx0, hy0, hx1, hy1 = 720, 28, 1200, 108
d.polygon([(X(hx0), X(hy0)), (X(hx1), X(hy0)), (X(hx1+28), X((hy0+hy1)/2)), (X(hx1), X(hy1)), (X(hx0), X(hy1)), (X(hx0-28), X((hy0+hy1)/2))], fill=(48, 32, 24, 235), outline=GOLDL)
text(d, (960, 68), "選擇角色", f(SER, 42), GOLDL, anchor='mm')

cards = [
    dict(label="角色一", cloth="日本古式平民裝", weapon="新手武器：木刀", art="../v2/poorstart_japanese_clean.png", sel=True),
    dict(label="角色二", cloth="歐洲古式平民裝", weapon="新手武器：木棍", art="../v2/poorstart_european_clean.png", sel=False),
    dict(label="角色三", cloth="中國古式平民裝", weapon="新手武器：木杖", art="../v2/poorstart_chinese_clean.png", sel=False),
]
cw, gap = 500, 46
x_start = (1920 - (cw*3 + gap*2)) / 2
for i, c in enumerate(cards):
    x0 = x_start + i*(cw+gap)
    x1 = x0 + cw
    cx = (x0+x1)/2
    top, bot = (150, 850) if c['sel'] else (176, 876)
    if c['sel']:
        im = glow_behind(im, x0-16, top-16, x1+16, bot+16, (255, 190, 90, 130))
    shadow_rect(im, x0, top, x1, bot, a=170, blur=18, off=10)
    texture_fill(im, x0, top, x1, bot, base=(28, 22, 20) if c['sel'] else (20, 17, 16), r=16)
    d = ImageDraw.Draw(im, 'RGBA')
    ornate_frame(d, x0, top, x1, bot, selected=c['sel'], r=16)
    nameplate(d, cx, top+52, c['label'])
    tag(d, x1-22, top+52, "名字未定", anchor='rm')
    im = paste_char(im, c['art'], cx, bot-128, 470)
    d = ImageDraw.Draw(im, 'RGBA')
    d.line([X(x0+42), X(bot-112), X(x1-42), X(bot-112)], fill=(176, 140, 78, 210), width=X(2))
    text(d, (cx, bot-82), c['cloth'], f(SAN, 24), PARCH, anchor='mm', shadow=False)
    text(d, (cx, bot-48), c['weapon'], f(SAN, 24), GOLDL, anchor='mm', shadow=False)
    tag(d, x1-20, bot-48, "建議", anchor='rm')
    if c['sel']:
        text(d, (cx, bot-18), "已選擇", f(SER, 22), GOLDL, anchor='mm')
    else:
        text(d, (cx, bot-18), "撳一下選擇", f(SAN, 20), MUTED, anchor='mm', shadow=False)

button(im, d, 80, 940, 290, 1024, "返回", (58, 42, 30), edge=GOLD, size=32)
d = ImageDraw.Draw(im, 'RGBA')
tag(d, 304, 982, "建議")
button(im, d, 1420, 928, 1840, 1032, "下一步", (124, 42, 36), edge=GOLDL, size=44, bw=3)
d = ImageDraw.Draw(im, 'RGBA')
text(d, (960, 982), "揀好角色後，進入開局設定", f(SAN, 24), PARCH, anchor='mm')
im.convert('RGB').resize((W, H), Image.LANCZOS).save('02_character_select_v4.png')
print('select')

# ---------------- setup ----------------
im = backdrop(55)
d = ImageDraw.Draw(im, 'RGBA')
hx0, hy0, hx1, hy1 = 720, 28, 1200, 108
d.polygon([(X(hx0), X(hy0)), (X(hx1), X(hy0)), (X(hx1+28), X((hy0+hy1)/2)), (X(hx1), X(hy1)), (X(hx0), X(hy1)), (X(hx0-28), X((hy0+hy1)/2))], fill=(48, 32, 24, 235), outline=GOLDL)
text(d, (960, 68), "開局設定", f(SER, 42), GOLDL, anchor='mm')

lx0, ly0, lx1, ly1 = 70, 140, 700, 890
shadow_rect(im, lx0, ly0, lx1, ly1, a=170, blur=18, off=10)
texture_fill(im, lx0, ly0, lx1, ly1, base=(26, 21, 19), r=16)
d = ImageDraw.Draw(im, 'RGBA')
ornate_frame(d, lx0, ly0, lx1, ly1, selected=True, r=16)
cx = (lx0+lx1)/2
nameplate(d, cx, ly0+54, "角色一")
tag(d, lx1-22, ly0+54, "名字未定", anchor='rm')
im = paste_char(im, '../v2/poorstart_japanese_clean.png', cx, ly1-108, 530)
d = ImageDraw.Draw(im, 'RGBA')
d.line([X(lx0+46), X(ly1-92), X(lx1-46), X(ly1-92)], fill=(176, 140, 78, 210), width=X(2))
text(d, (cx, ly1-60), "日本古式平民裝", f(SAN, 26), PARCH, anchor='mm', shadow=False)
text(d, (cx, ly1-28), "新手武器：木刀", f(SAN, 26), GOLDL, anchor='mm', shadow=False)

rx0, ry0, rx1, ry1 = 750, 140, 1850, 890
shadow_rect(im, rx0, ry0, rx1, ry1, a=170, blur=18, off=10)
texture_fill(im, rx0, ry0, rx1, ry1, base=(22, 18, 16), r=16)
d = ImageDraw.Draw(im, 'RGBA')
ornate_frame(d, rx0, ry0, rx1, ry1, selected=False, r=16)
text(d, (rx0+42, ry0+46), "出發前要選好", f(SER, 32), GOLDL, anchor='lm')
tag(d, rx1-28, ry0+46, "建議", anchor='rm')
text(d, (rx0+42, ry0+92), "參考《騎馬與砍殺》，開局設定一次過揀好。下面只係示意，正式選項之後接入。", f(SAN, 22), MUTED, anchor='lm', shadow=False)

def slot_box(d, x, y, w, h, selected=False):
    d.rounded_rectangle([X(x), X(y), X(x+w), X(y+h)], radius=X(8), fill=(28, 22, 18, 230), outline=GOLDL if selected else (150, 120, 70), width=X(3 if selected else 2))

def draw_pennant(d, x, y, w, h, cloth, selected=False):
    slot_box(d, x, y, w, h, selected)
    # simple schematic swallow-tail, not a final flag design
    px = x + 22
    d.line([X(px), X(y+16), X(px), X(y+h-14)], fill=(196, 176, 130), width=X(3))
    top = y + 22
    bot = y + h - 28
    mid = (top + bot) / 2
    d.polygon([
        (X(px+3), X(top)), (X(x+w-18), X(top+6)), (X(x+w-32), X(mid)),
        (X(x+w-16), X(bot-4)), (X(px+3), X(bot))
    ], fill=cloth, outline=(230, 214, 180))

def draw_icon(d, x, y, w, h, kind, selected=False):
    slot_box(d, x, y, w, h, selected)
    cx, cy = x + w/2, y + h/2
    col = (214, 196, 150)
    if kind == 'helm':
        d.pieslice([X(cx-22), X(cy-26), X(cx+22), X(cy+16)], 180, 360, fill=col)
        d.rectangle([X(cx-22), X(cy-6), X(cx+22), X(cy+16)], fill=col)
        d.rectangle([X(cx-16), X(cy-2), X(cx+16), X(cy+6)], fill=(40, 32, 26))
    elif kind == 'shield':
        d.polygon([(X(cx-20), X(cy-22)), (X(cx+20), X(cy-22)), (X(cx+18), X(cy+6)), (X(cx), X(cy+26)), (X(cx-18), X(cy+6))], fill=col)
    else:
        d.ellipse([X(cx-16), X(cy-20), X(cx+16), X(cy+8)], fill=col)
        d.polygon([(X(cx-18), X(cy+4)), (X(cx+18), X(cy+4)), (X(cx+22), X(cy+24)), (X(cx-22), X(cy+24))], fill=col)

def draw_color(d, x, y, w, h, col, selected=False):
    slot_box(d, x, y, w, h, selected)
    d.rounded_rectangle([X(x+16), X(y+16), X(x+w-16), X(y+h-16)], radius=X(6), fill=col, outline=(230, 214, 180), width=X(1))

rows = [
    ("玩家旗", "pennant"),
    ("玩家圖示", "icon"),
    ("旗色", "color"),
]
ry = ry0 + 124
row_h = 196
for title, kind in rows:
    d.rounded_rectangle([X(rx0+28), X(ry), X(rx1-28), X(ry+row_h-16)], radius=X(10), fill=(24, 18, 16, 150), outline=(140, 110, 64), width=X(2))
    text(d, (rx0+52, ry+36), title, f(SER, 30), PARCH, anchor='lm')
    tag(d, rx0+52 + d.textlength(title, font=f(SER, 30))/S + 18, ry+36, "示意")
    sw, sh = 250, 112
    gap_s = 22
    sx = rx0 + 52
    sy = ry + 62
    if kind == 'pennant':
        cols = [(236, 232, 220), (132, 36, 38), (46, 62, 96)]
        for k, col in enumerate(cols):
            draw_pennant(d, sx + k*(sw+gap_s), sy, sw, sh, col, selected=(k==0))
    elif kind == 'icon':
        for k, ic in enumerate(['helm', 'shield', 'bust']):
            draw_icon(d, sx + k*(sw+gap_s), sy, sw, sh, ic, selected=(k==0))
    else:
        cols = [(236, 232, 220), (140, 36, 40), (48, 70, 112), (176, 140, 64)]
        sw2 = 180
        for k, col in enumerate(cols):
            draw_color(d, sx + k*(sw2+18), sy, sw2, sh, col, selected=(k==0))
    ry += row_h

button(im, d, 80, 940, 290, 1024, "返回", (58, 42, 30), edge=GOLD, size=32)
d = ImageDraw.Draw(im, 'RGBA')
button(im, d, 1420, 928, 1840, 1032, "出發", (124, 42, 36), edge=GOLDL, size=46, bw=3)
d = ImageDraw.Draw(im, 'RGBA')
text(d, (960, 982), "全部選好先進入世界地圖", f(SAN, 24), PARCH, anchor='mm')
im.convert('RGB').resize((W, H), Image.LANCZOS).save('03_start_setup_v4.png')
print('setup')

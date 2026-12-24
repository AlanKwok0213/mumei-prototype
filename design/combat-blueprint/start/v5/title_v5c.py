import sys
sys.path.insert(0, '/workspace/mumei-combat-blueprint/start')
from common import *
import numpy as np

BG = Image.open('knight_threequarter.jpg').convert('RGB').resize((W*S, H*S), Image.LANCZOS)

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
BG = Image.open('knight_threequarter.jpg').convert('RGB').resize((W*S, H*S), Image.LANCZOS)
im = backdrop(8)
d = ImageDraw.Draw(im, 'RGBA')

shadow_rect(im, 1040, 120, 1840, 420, a=190, blur=26, off=12)
d = ImageDraw.Draw(im, 'RGBA')
texture_fill(im, 1040, 120, 1840, 420, base=(18, 14, 13), r=16)
d = ImageDraw.Draw(im, 'RGBA')
ornate_frame(d, 1040, 120, 1840, 420, selected=True, r=16)
text(d, (1440, 258), "無銘之途", f(SER, 120), GOLDL, anchor='mm')
ornament_line(d, 1140, 1740, 368)

bx0, bx1 = 1180, 1700
button(im, d, bx0, 500, bx1, 598, "開始遊戲", (124, 42, 36), edge=GOLDL, size=44, bw=3)
d = ImageDraw.Draw(im, 'RGBA')
button(im, d, bx0+36, 630, bx1-36, 710, "繼續", (48, 34, 26), edge=GOLD, size=32)
d = ImageDraw.Draw(im, 'RGBA')
tag(d, bx1-16, 670, "建議", anchor='rm')
button(im, d, bx0+36, 736, bx1-36, 816, "設定", (48, 34, 26), edge=GOLD, size=32)
d = ImageDraw.Draw(im, 'RGBA')
tag(d, bx1-16, 776, "建議", anchor='rm')
im.convert('RGB').resize((W, H), Image.LANCZOS).save('01_title_start_v5c.png')
print('title')


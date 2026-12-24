import sys
sys.path.insert(0, '/workspace/mumei-combat-blueprint/start')
from common import *

BG = Image.open('knight_uo.jpg').convert('RGB').resize((W*S, H*S), Image.LANCZOS)
im = BG.convert('RGBA')

def logo_title(cx, cy, label, size=128):
    font = f(SER, size)
    layer = Image.new('RGBA', im.size, (0,0,0,0))
    d = ImageDraw.Draw(layer)
    # drop shadow
    d.text((X(cx+5), X(cy+8)), label, font=font, fill=(30, 22, 18, 150), anchor='mm',
           stroke_width=X(10), stroke_fill=(30, 22, 18, 120))
    # outer dark edge
    d.text((X(cx), X(cy)), label, font=font, fill=(18, 16, 16), anchor='mm',
           stroke_width=X(9), stroke_fill=(28, 24, 22))
    # silver rim
    d.text((X(cx), X(cy)), label, font=font, fill=(16, 14, 14), anchor='mm',
           stroke_width=X(5), stroke_fill=(214, 216, 220))
    # inner pale line
    d.text((X(cx), X(cy)), label, font=font, fill=(22, 20, 20), anchor='mm',
           stroke_width=X(2), stroke_fill=(245, 246, 248))
    # black face
    d.text((X(cx), X(cy)), label, font=font, fill=(14, 12, 12), anchor='mm')
    im.alpha_composite(layer)

def banner(x0, x1, y, h=34):
    d = ImageDraw.Draw(im, 'RGBA')
    # pointed ribbon
    tip = 46
    pts = [
        (x0, y), (x1, y),
        (x1+tip, y+h/2), (x1, y+h),
        (x0, y+h), (x0-tip, y+h/2),
    ]
    d.polygon([(X(a), X(b)) for a,b in pts], fill=(36, 78, 132, 240), outline=(18, 36, 68))
    # gold edges
    d.line([(X(x0), X(y+3)), (X(x1), X(y+3))], fill=(214, 176, 96), width=X(3))
    d.line([(X(x0), X(y+h-3)), (X(x1), X(y+h-3))], fill=(214, 176, 96), width=X(3))
    # small center ornament
    mx = (x0+x1)/2
    my = y+h/2
    d.polygon([(X(mx), X(my-9)), (X(mx+14), X(my)), (X(mx), X(my+9)), (X(mx-14), X(my))], fill=(222, 186, 104), outline=(90, 64, 28))

def gold_ring(cx, cy, r=62):
    d = ImageDraw.Draw(im, 'RGBA')
    d.ellipse([X(cx-r), X(cy-r), X(cx+r), X(cy+r)], outline=(168, 122, 42), width=X(10))
    d.ellipse([X(cx-r+4), X(cy-r+4), X(cx+r-4), X(cy+r-4)], outline=(236, 198, 92), width=X(5))
    d.ellipse([X(cx-r+12), X(cy-r+12), X(cx+r-12), X(cy+r-12)], outline=(120, 84, 28), width=X(2))

cx = 1480
cy = 200
gold_ring(1125, 210, 70)
logo_title(cx, cy, "無銘之途", 124)
banner(1160, 1780, 286, 32)

def uo_button(x0, y0, x1, y1, label, primary=False):
    sh = Image.new('RGBA', im.size, (0,0,0,0))
    sd = ImageDraw.Draw(sh)
    sd.rounded_rectangle([X(x0+4), X(y0+8), X(x1+4), X(y1+8)], radius=X(8), fill=(20, 12, 10, 110))
    sh = sh.filter(ImageFilter.GaussianBlur(X(8)))
    im.alpha_composite(sh)
    dd = ImageDraw.Draw(im, 'RGBA')
    fill = (28, 42, 78, 235) if primary else (32, 38, 58, 220)
    dd.rounded_rectangle([X(x0), X(y0), X(x1), X(y1)], radius=X(6), fill=fill, outline=(196, 158, 82), width=X(3))
    dd.rounded_rectangle([X(x0+6), X(y0+6), X(x1-6), X(y1-6)], radius=X(4), outline=(120, 92, 48, 200), width=X(1))
    midy = (y0+y1)/2
    for ex, sgn in ((x0, 1), (x1, -1)):
        dd.polygon([
            (X(ex + sgn*8), X(midy-16)),
            (X(ex + sgn*22), X(midy)),
            (X(ex + sgn*8), X(midy+16)),
            (X(ex - sgn*6), X(midy)),
        ], fill=(46, 58, 92), outline=(214, 176, 96))
        dd.ellipse([X(ex + sgn*10 - 3), X(midy-3), X(ex + sgn*10 + 3), X(midy+3)], fill=(232, 206, 140))
    col = (246, 226, 170) if primary else (232, 220, 190)
    text(dd, ((x0+x1)/2, midy), label, f(SER, 40 if primary else 34), col, anchor='mm')

uo_button(1160, 450, 1720, 542, "開始遊戲", primary=True)
uo_button(1196, 568, 1684, 646, "繼續")
uo_button(1196, 670, 1684, 748, "設定")

im.convert('RGB').resize((W, H), Image.LANCZOS).save('01_title_start_v6b.png')
print('ok')

import sys
sys.path.insert(0, '/workspace/mumei-combat-blueprint/start')
from common import *

BG = Image.open('knight_uo.jpg').convert('RGB').resize((W*S, H*S), Image.LANCZOS)
im = BG.convert('RGBA')

def shadow_text(d, xy, s, font, fill, stroke, sw):
    x, y = xy
    d.text((X(x+3), X(y+5)), s, font=font, fill=(40, 24, 16, 140), anchor='mm', stroke_width=X(sw), stroke_fill=(40, 24, 16, 120))
    d.text((X(x), X(y)), s, font=font, fill=fill, anchor='mm', stroke_width=X(sw), stroke_fill=stroke)

# ornamental title, no heavy plaque: thin gold rules and flourishes
d = ImageDraw.Draw(im, 'RGBA')
cx = 1440
shadow_text(d, (cx, 210), "無銘之途", f(SER, 132), (248, 236, 206), (62, 40, 28), 3)

gold = (214, 176, 96, 235)
gold_d = (120, 86, 40, 230)
def rule(y, x0, x1):
    d.line([(X(x0), X(y)), (X(x1), X(y))], fill=gold, width=X(3))
    d.line([(X(x0), X(y+5)), (X(x1), X(y+5))], fill=gold_d, width=X(1))
rule(292, 1120, 1760)
# center diamond
for dx, dy in ((0, -8),):
    pass
d.polygon([(X(cx), X(284)), (X(cx+12), X(294)), (X(cx), X(304)), (X(cx-12), X(294))], fill=(232, 198, 120), outline=(90, 62, 28))
# end curls
for ex, sgn in ((1120, -1), (1760, 1)):
    d.arc([X(ex-18 if sgn<0 else ex-6), X(278), X(ex+6 if sgn<0 else ex+18), X(310)], 200 if sgn<0 else 340, 20 if sgn<0 else 160, fill=gold, width=X(3))

def uo_button(x0, y0, x1, y1, label, primary=False):
    # dark navy panel with gold trim and small gold end ornaments
    sh = Image.new('RGBA', im.size, (0,0,0,0))
    sd = ImageDraw.Draw(sh)
    sd.rounded_rectangle([X(x0+4), X(y0+8), X(x1+4), X(y1+8)], radius=X(8), fill=(20, 12, 10, 110))
    sh = sh.filter(ImageFilter.GaussianBlur(X(8)))
    im.alpha_composite(sh)
    dd = ImageDraw.Draw(im, 'RGBA')
    fill = (28, 42, 78, 235) if primary else (32, 38, 58, 220)
    dd.rounded_rectangle([X(x0), X(y0), X(x1), X(y1)], radius=X(6), fill=fill, outline=(196, 158, 82), width=X(3))
    dd.rounded_rectangle([X(x0+6), X(y0+6), X(x1-6), X(y1-6)], radius=X(4), outline=(120, 92, 48, 200), width=X(1))
    # end ornaments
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

uo_button(1160, 430, 1720, 522, "開始遊戲", primary=True)
uo_button(1196, 548, 1684, 626, "繼續")
uo_button(1196, 650, 1684, 728, "設定")

im.convert('RGB').resize((W, H), Image.LANCZOS).save('01_title_start_v6.png')
print('ok')

import sys
sys.path.insert(0, '/workspace/mumei-combat-blueprint/start')
from common import *
from PIL import ImageFont

BG = Image.open('knight_sts2.jpg').convert('RGB').resize((W*S, H*S), Image.LANCZOS)
im = BG.copy()

SERIF = '/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc'
SANS = '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'

def font(path, size, index=0):
    return ImageFont.truetype(path, int(size*S), index=index)

def outlined(d, xy, s, fnt, fill, outline, ow, shadow=True):
    x, y = xy
    if shadow:
        d.text((X(x+6), X(y+8)), s, font=fnt, fill=(20, 8, 16, 180), anchor='mm', stroke_width=X(ow), stroke_fill=(20, 8, 16, 180))
    d.text((X(x), X(y)), s, font=fnt, fill=fill, anchor='mm', stroke_width=X(ow), stroke_fill=outline)

d = ImageDraw.Draw(im, 'RGBA')
# title: big painted letters, no plaque
title_font = font(SERIF, 150)
outlined(d, (1430, 230), "無銘之途", title_font, (255, 214, 64), (48, 16, 28), 8)

# menu: plain text, no button boxes
menu_font = font(SANS, 46)
items = [("開始遊戲", 470, (255, 236, 170)), ("繼續", 560, (236, 226, 214)), ("設定", 640, (236, 226, 214))]
for label, y, col in items:
    outlined(d, (1430, y), label, menu_font, col, (36, 14, 24), 4)

im.convert('RGB').resize((W, H), Image.LANCZOS).save('01_title_start_v5f.png')
print('ok')

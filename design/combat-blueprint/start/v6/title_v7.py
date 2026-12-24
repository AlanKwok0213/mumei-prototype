import sys
sys.path.insert(0, '/workspace/mumei-combat-blueprint/start')
from common import *
import os, numpy as np
os.chdir('/workspace/mumei-combat-blueprint/start/v6')

BG = Image.open('v7_bg_gen1.jpg').convert('RGB').resize((W*S, H*S), Image.LANCZOS)
im = BG.convert('RGBA')
paper = BG.crop((X(1300), X(60), X(1860), X(400)))

logo = Image.open('logo_cut.png').convert('RGBA')
LW = 740
LH = int(round(logo.height * LW / logo.width))
logo = logo.resize((X(LW), X(LH)), Image.LANCZOS)
lx = 1850 - LW
ly = 70
sh = Image.new('RGBA', im.size, (0,0,0,0))
a = logo.getchannel('A').point(lambda v: int(v*0.45))
shadow = Image.new('RGBA', logo.size, (60,40,20,255)); shadow.putalpha(a)
sh.paste(shadow, (X(lx+5), X(ly+9)), shadow)
sh = sh.filter(ImageFilter.GaussianBlur(X(7)))
im.alpha_composite(sh)
im.alpha_composite(logo, (X(lx), X(ly)))

GOLD_D=(104,74,34); GOLD_M=(184,146,76); GOLD_L=(226,196,128)
def diamond(d, px, py, r, fill=(44,80,134)):
    d.polygon([(X(px), X(py-r)), (X(px+r*0.75), X(py)), (X(px), X(py+r)), (X(px-r*0.75), X(py))], fill=fill, outline=GOLD_D)

def plate(cx, cy, w, h, label, primary=False):
    x0, x1 = cx - w/2, cx + w/2
    y0, y1 = cy - h/2, cy + h/2
    rad = h*0.16
    shl = Image.new('RGBA', im.size, (0,0,0,0)); sd = ImageDraw.Draw(shl)
    sd.rounded_rectangle([X(x0), X(y0+7), X(x1), X(y1+9)], radius=X(rad), fill=(60,40,18,120))
    shl = shl.filter(ImageFilter.GaussianBlur(X(7)))
    im.alpha_composite(shl)
    mask = Image.new('L', im.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle([X(x0), X(y0), X(x1), X(y1)], radius=X(rad), fill=255)
    tex = paper.resize((X(w+10), X(h+10)), Image.LANCZOS).convert('RGB')
    t = np.array(tex).astype(float)
    tint = np.array([246, 234, 206]) if primary else np.array([234, 220, 190])
    t = t*0.35 + tint*0.65
    fill = Image.new('RGBA', im.size, (0,0,0,0))
    fill.paste(Image.fromarray(t.clip(0,255).astype('uint8')).convert('RGBA'), (X(x0-5), X(y0-5)))
    im.paste(fill, (0,0), mask)
    d = ImageDraw.Draw(im, 'RGBA')
    d.rounded_rectangle([X(x0), X(y0), X(x1), X(y1)], radius=X(rad), outline=GOLD_D, width=X(4))
    ins=5
    d.rounded_rectangle([X(x0+ins), X(y0+ins), X(x1-ins), X(y1-ins)], radius=X(rad*0.8), outline=GOLD_M, width=X(2))
    ins2=9
    d.rounded_rectangle([X(x0+ins2), X(y0+ins2), X(x1-ins2), X(y1-ins2)], radius=X(rad*0.6), outline=(*GOLD_L, 210), width=X(1))
    # corner ornaments: small gold curls inside corners
    cr = h*0.13
    for (cxr, cyr, a0) in ((x0+ins2+cr*0.6, y0+ins2+cr*0.6, 180), (x1-ins2-cr*0.6, y0+ins2+cr*0.6, 270), (x1-ins2-cr*0.6, y1-ins2-cr*0.6, 0), (x0+ins2+cr*0.6, y1-ins2-cr*0.6, 90)):
        d.arc([X(cxr-cr), X(cyr-cr), X(cxr+cr), X(cyr+cr)], start=a0, end=a0+90, fill=GOLD_M, width=X(2))
    # end diamonds on the side edges
    for ex in (x0, x1):
        diamond(d, ex, cy, h*0.12)
    col = (34, 24, 16) if primary else (50, 36, 24)
    text(d, (cx, cy), label, f(SER, 44 if primary else 38), col, anchor='mm', shadow=False)

cxb = lx + LW/2
plate(cxb, 525, 580, 98, "開始遊戲", primary=True)
plate(cxb, 650, 520, 86, "繼續")
plate(cxb, 766, 520, 86, "設定")

im.convert('RGB').resize((W, H), Image.LANCZOS).save('v7_comp_try3.png')
print('ok')

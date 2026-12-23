#!/usr/bin/env python3
"""Generate sprites with transparency and simple painted backgrounds for 無銘之途 prototype."""
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import os, hashlib, uuid, json

ROOT = "/workspace/mumei-prototype"
RES = f"{ROOT}/Assets/Resources/Sprites"
BG = f"{ROOT}/Assets/Art/Backgrounds"
UI = f"{ROOT}/Assets/Resources/Sprites/UI"
os.makedirs(RES, exist_ok=True)
os.makedirs(BG, exist_ok=True)
os.makedirs(UI, exist_ok=True)
os.makedirs(f"{RES}/Slash", exist_ok=True)

def chroma_key(path, out, thresh=42):
    im = Image.open(path).convert("RGBA")
    px = im.load()
    w, h = im.size
    # sample corners for bg color
    samples = [px[2,2], px[w-3,2], px[2,h-3], px[w-3,h-3]]
    br = sum(s[0] for s in samples)//4
    bg = sum(s[1] for s in samples)//4
    bb = sum(s[2] for s in samples)//4
    for y in range(h):
        for x in range(w):
            r,g,b,a = px[x,y]
            if abs(r-br)<thresh and abs(g-bg)<thresh and abs(b-bb)<thresh:
                px[x,y] = (r,g,b,0)
    im.save(out)
    print("keyed", out)

# Key character combat sprites and portraits
chroma_key(f"{RES}/samurai_idle.png", f"{RES}/samurai_idle.png")
chroma_key(f"{RES}/samurai_attack.png", f"{RES}/samurai_attack.png")
for i in range(1,8):
    p = f"{RES}/Slash/frame_0{i}.png"
    if os.path.exists(p):
        chroma_key(p, p)

# Portraits for map/UI
for name in ["samurai_portrait","knight_portrait","general_portrait"]:
    src = f"{ROOT}/Assets/Art/Characters/{name}.png"
    if os.path.exists(src):
        chroma_key(src, f"{RES}/{name}.png", thresh=38)

# Simple enemy placeholder (bandit silhouette illustrated style)
def make_enemy(path, color=(90,70,80)):
    im = Image.new("RGBA", (256, 320), (0,0,0,0))
    d = ImageDraw.Draw(im)
    # body
    d.ellipse([78,20,178,120], fill=(40,35,45,255), outline=(20,18,25,255), width=3)
    d.rectangle([95,100,160,220], fill=color+(255,))
    d.polygon([(95,220),(70,300),(110,300),(130,220)], fill=(50,40,45,255))
    d.polygon([(160,220),(145,300),(185,300),(175,220)], fill=(50,40,45,255))
    d.rectangle([60,110,95,180], fill=color+(255,))
    d.rectangle([160,110,200,180], fill=color+(255,))
    # mask face - dark with slit eyes
    d.ellipse([95,40,160,100], fill=(25,22,28,255))
    d.rectangle([108,62,122,68], fill=(180,40,40,255))
    d.rectangle([133,62,147,68], fill=(180,40,40,255))
    im.save(path)
    print("enemy", path)

make_enemy(f"{RES}/enemy_bandit.png", (110,55,55))
make_enemy(f"{RES}/enemy_elite.png", (70,50,110))

# Painted-looking backgrounds (gradient + soft shapes, not pixel)
def painted_bg(path, colors, title=""):
    w,h = 1280,720
    im = Image.new("RGB", (w,h))
    d = ImageDraw.Draw(im)
    # vertical-ish gradient bands
    for y in range(h):
        t = y/h
        r = int(colors[0][0]*(1-t)+colors[1][0]*t)
        g = int(colors[0][1]*(1-t)+colors[1][1]*t)
        b = int(colors[0][2]*(1-t)+colors[1][2]*t)
        d.line([(0,y),(w,y)], fill=(r,g,b))
    # soft fog shapes
    overlay = Image.new("RGBA", (w,h), (0,0,0,0))
    od = ImageDraw.Draw(overlay)
    for i, cx in enumerate([200,500,900,1100]):
        od.ellipse([cx-180, 380+i*10, cx+220, 720], fill=(*colors[2], 70))
    # distant mountains/trees silhouettes
    od.polygon([(0,480),(120,360),(240,470),(360,340),(500,460),(640,300),(800,450),(960,320),(1120,470),(1280,380),(1280,720),(0,720)], fill=(*colors[3], 120))
    # ground strip
    od.rectangle([0,560,w,h], fill=(*colors[4], 200))
    im = Image.alpha_composite(im.convert("RGBA"), overlay).convert("RGB")
    # slight blur for painted feel
    im = im.filter(ImageFilter.GaussianBlur(radius=1.2))
    im.save(path, quality=92)
    print("bg", path)

painted_bg(f"{BG}/bg_forest.jpg", [(40,70,55),(18,28,35),(60,90,70),(20,40,30),(35,50,30)])
painted_bg(f"{BG}/bg_ruins.jpg", [(70,55,50),(25,20,30),(90,70,60),(40,30,35),(45,35,30)])
painted_bg(f"{BG}/bg_mountain.jpg", [(90,100,120),(30,35,55),(120,130,150),(50,55,70),(55,50,45)])
painted_bg(f"{BG}/bg_map.jpg", [(35,40,55),(15,18,28),(50,55,70),(25,30,40),(30,32,40)])
# copy into Resources too
for name in ["bg_forest.jpg","bg_ruins.jpg","bg_mountain.jpg","bg_map.jpg"]:
    Image.open(f"{BG}/{name}").save(f"{RES}/{name}", quality=92)

# Dice face icons
ACTIONS = [
    ("attack", (200,60,60), "攻"),
    ("defense", (60,120,200), "防"),
    ("heal", (60,180,100), "回"),
    ("move", (200,170,60), "移"),
    ("turn", (180,100,200), "轉"),
    ("blank", (90,90,100), "空"),
    ("heavy", (220,40,40), "重"),
]
try:
    font = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoSansCJK-Bold.ttc", 54)
except Exception:
    try:
        font = ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", 54)
    except Exception:
        fonts = []
        for root,dirs,files in os.walk("/usr/share/fonts"):
            for f in files:
                if f.lower().endswith((".ttf",".otf",".ttc")) and ("noto" in f.lower() or "cjk" in f.lower() or "droid" in f.lower()):
                    fonts.append(os.path.join(root,f))
        font = ImageFont.truetype(fonts[0], 54) if fonts else ImageFont.load_default()

for key, col, label in ACTIONS:
    im = Image.new("RGBA", (128,128), (0,0,0,0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([4,4,124,124], radius=22, fill=(30,28,35,240), outline=col+(255,), width=5)
    d.rounded_rectangle([16,16,112,112], radius=16, fill=col+(220,))
    # text
    bbox = d.textbbox((0,0), label, font=font)
    tw, th = bbox[2]-bbox[0], bbox[3]-bbox[1]
    d.text(((128-tw)/2, (128-th)/2 - 4), label, fill=(255,255,255,255), font=font)
    im.save(f"{UI}/die_{key}.png")
    print("die", key)

# Node icons for map
NODES = [
    ("battle", (180,70,70), "戰"),
    ("elite", (160,60,180), "精"),
    ("chest", (200,160,50), "箱"),
    ("shop", (70,150,200), "店"),
    ("rest", (70,180,120), "息"),
    ("event", (200,120,60), "探"),
    ("boss", (220,40,40), "王"),
]
for key, col, label in NODES:
    im = Image.new("RGBA", (96,96), (0,0,0,0))
    d = ImageDraw.Draw(im)
    d.ellipse([4,4,92,92], fill=(25,22,30,240), outline=col+(255,), width=4)
    d.ellipse([14,14,82,82], fill=col+(210,))
    try:
        f2 = ImageFont.truetype(font.path, 36) if hasattr(font,'path') else font
    except Exception:
        f2 = font
    bbox = d.textbbox((0,0), label, font=f2)
    tw, th = bbox[2]-bbox[0], bbox[3]-bbox[1]
    d.text(((96-tw)/2, (96-th)/2 - 2), label, fill=(255,255,255,255), font=f2)
    im.save(f"{UI}/node_{key}.png")

# Button / panel
panel = Image.new("RGBA", (400,120), (20,18,28,210))
d = ImageDraw.Draw(panel)
d.rounded_rectangle([2,2,398,118], radius=12, outline=(180,150,90,255), width=3)
panel.save(f"{UI}/panel.png")
btn = Image.new("RGBA", (220,64), (0,0,0,0))
d = ImageDraw.Draw(btn)
d.rounded_rectangle([2,2,218,62], radius=10, fill=(140,50,50,240), outline=(220,180,100,255), width=3)
btn.save(f"{UI}/btn.png")
print("DONE assets")

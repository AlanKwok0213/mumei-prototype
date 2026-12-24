
from PIL import Image, ImageDraw
import numpy as np
def load(p): return np.asarray(Image.open(p).convert('RGBA')).astype(int)
def sh(a,box,sc=4,bg=(255,0,255)):
    im=Image.fromarray(a.clip(0,255).astype(np.uint8),'RGBA'); b=Image.new('RGBA',im.size,bg+(255,)); b.alpha_composite(im)
    d=ImageDraw.Draw(b)
    for x in range(0,b.width,10): d.line([(x,0),(x,b.height)],fill=(0,140,0))
    for y in range(0,b.height,10): d.line([(0,y),(b.width,y)],fill=(0,140,0))
    for x in range(0,b.width,20): d.text((x+1,box[1]+1),str(x),fill=(255,255,0))
    for y in range(0,b.height,20): d.text((box[0]+1,y+1),str(y),fill=(255,255,0))
    c=b.convert('RGB').crop(box); return c.resize((c.width*sc,c.height*sc),Image.NEAREST)
R='/workspace/mumei-combat-blueprint/start/'
v=load(R+'v15/chars/char_v15_japanese.png'); vp=np.zeros_like(load('comp6_japanese.png')); vp[40:]=v
box=(160,80,215,170)
ts=[sh(vp,box),sh(load('comp6_japanese.png'),box),sh(load('comp10_japanese.png'),box)]
o=Image.new('RGB',(sum(t.width+4 for t in ts),ts[0].height)); x=0
for t in ts: o.paste(t,(x,0)); x+=t.width+4
o.save('insp58_jp.png')

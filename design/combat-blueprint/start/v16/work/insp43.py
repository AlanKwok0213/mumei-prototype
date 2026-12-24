
from PIL import Image, ImageDraw
import numpy as np
def load(p): return np.asarray(Image.open(p).convert('RGBA')).astype(int)
def sh(a,box,sc=3,bg=(255,0,255)):
    im=Image.fromarray(a.clip(0,255).astype(np.uint8),'RGBA'); b=Image.new('RGBA',im.size,bg+(255,)); b.alpha_composite(im)
    d=ImageDraw.Draw(b)
    for x in range(0,b.width,20): d.line([(x,0),(x,b.height)],fill=(0,120,0),width=1)
    for y in range(0,b.height,20): d.line([(0,y),(b.width,y)],fill=(0,120,0),width=1)
    for x in range(0,b.width,20): d.text((x+1,1),str(x),fill=(0,60,0))
    for y in range(0,b.height,20): d.text((1,y+1),str(y),fill=(0,60,0))
    c=b.convert('RGB').crop(box); return c.resize((c.width*sc,c.height*sc),Image.LANCZOS)
for k,box in [('japanese',(80,0,400,330)),('european',(20,0,380,320)),('chinese',(10,0,370,320))]:
    src='comp6' if k=='japanese' else 'comp7'
    ts=[sh(np.load(f'p6_wa_{k}.npy'),box), sh(load(f'{src}_{k}.png'),box)]
    o=Image.new('RGB',(sum(t.width+4 for t in ts),ts[0].height)); x=0
    for t in ts: o.paste(t,(x,0)); x+=t.width+4
    o.save(f'insp43_{k}.png')

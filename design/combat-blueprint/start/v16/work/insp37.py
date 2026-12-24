
from PIL import Image
import numpy as np
def load(p): return np.asarray(Image.open(p).convert('RGBA')).astype(int)
def sh(a,box,sc=2,bg=(255,0,255)):
    im=Image.fromarray(a.clip(0,255).astype(np.uint8),'RGBA'); b=Image.new('RGBA',im.size,bg+(255,)); b.alpha_composite(im)
    c=b.convert('RGB').crop(box); return c.resize((c.width*sc,c.height*sc),Image.LANCZOS)
tiles=[]
for k in ['japanese','european','chinese']:
    wa=np.load(f'p6_wa_{k}.npy')
    tiles.append([sh(load(f'comp6_{k}.png'),(60,10,400,360)), sh(load(f'comp7_{k}.png'),(60,10,400,360)), sh(wa,(60,10,400,360))])
W=sum(t.width+4 for t in tiles[0]); H=sum(r[0].height+4 for r in tiles)
o=Image.new('RGB',(W,H)); y=0
for r in tiles:
    x=0
    for t in r: o.paste(t,(x,y)); x+=t.width+4
    y+=r[0].height+4
o.save('insp37.png')

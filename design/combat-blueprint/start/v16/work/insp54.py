
from PIL import Image
import numpy as np
def load(p): return np.asarray(Image.open(p).convert('RGBA')).astype(int)
def sh(a,box,sc=3,bg=(255,0,255)):
    im=Image.fromarray(a.clip(0,255).astype(np.uint8),'RGBA'); b=Image.new('RGBA',im.size,bg+(255,)); b.alpha_composite(im)
    c=b.convert('RGB').crop(box); return c.resize((c.width*sc,c.height*sc),Image.LANCZOS)
for k,src,box in [('japanese','comp6',(100,20,330,300)),('european','comp7',(110,40,310,280)),('chinese','comp7',(100,50,300,280))]:
    ts=[sh(load(f'{src}_{k}.png'),box),sh(load(f'comp8_{k}.png'),box)]
    o=Image.new('RGB',(sum(t.width+4 for t in ts),ts[0].height)); x=0
    for t in ts: o.paste(t,(x,0)); x+=t.width+4
    o.save(f'insp54_{k}.png')

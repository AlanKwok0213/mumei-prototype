
from PIL import Image
import numpy as np, cv2
R='/workspace/mumei-combat-blueprint/start/'
def load(p): return np.asarray(Image.open(p).convert('RGBA')).astype(int)
def sh(a,box,sc=4):
    im=Image.fromarray(a.clip(0,255).astype(np.uint8),'RGBA'); b=Image.new('RGBA',im.size,(255,0,255,255)); b.alpha_composite(im)
    c=b.convert('RGB').crop(box); return c.resize((c.width*sc,c.height*sc),Image.NEAREST)
k='european'
v15=load(R+f'v15/chars/char_v15_{k}.png'); c4=load(f'comp4_{k}.png'); wa=np.load(f'wa_{k}.npy'); c3=load(f'comp3_{k}.png')
box=(170,0,320,120)
tiles=[sh(v15,box),sh(c3,box),sh(c4,box),sh(wa,box)]
o=Image.new('RGB',(sum(t.width+6 for t in tiles),tiles[0].height)); x=0
for t in tiles: o.paste(t,(x,0)); x+=t.width+6
o.save('insp20.png')

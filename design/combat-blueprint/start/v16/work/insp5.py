
from PIL import Image
import numpy as np, cv2
R='/workspace/mumei-combat-blueprint/start/'
def load(p): return np.asarray(Image.open(p).convert('RGBA')).astype(int)
def show(a,box,bg,sc=4):
    im=Image.fromarray(a.clip(0,255).astype(np.uint8),'RGBA'); b=Image.new('RGBA',im.size,bg+(255,)); b.alpha_composite(im)
    c=b.convert('RGB').crop(box); return c.resize((c.width*sc,c.height*sc),Image.NEAREST)
k='chinese'
c4=load(f'comp4_{k}.png'); v15=load(R+f'v15/chars/char_v15_{k}.png'); wa=np.load(f'wa_{k}.npy'); mk=np.load(f'mk13_{k}.npy')
# eye region of chinese ~ x 190-250 y 100-135
box=(185,95,265,140)
tiles=[show(v15,box,(255,0,255)),show(c4,box,(255,0,255)),show(wa,box,(255,0,255))]
mkc=np.dstack([mk*255]*3+[np.full(mk.shape,255)]).astype(int)
tiles.append(show(mkc,box,(255,0,255)))
# european top
k='european'
c4=load(f'comp4_{k}.png'); v15=load(R+f'v15/chars/char_v15_{k}.png'); wa=np.load(f'wa_{k}.npy')
box=(170,0,300,110)
tiles2=[show(v15,box,(255,0,255),3),show(c4,box,(255,0,255),3),show(wa,box,(255,0,255),3)]
o=Image.new('RGB',(1400,600),(80,80,80)); x=0
for t in tiles: o.paste(t,(x,0)); x+=t.width+8
x=0
for t in tiles2: o.paste(t,(x,220)); x+=t.width+8
o.save('insp5.png')

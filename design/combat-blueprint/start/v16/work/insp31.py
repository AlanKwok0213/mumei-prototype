
from PIL import Image
import numpy as np
R='/workspace/mumei-combat-blueprint/start/'
rows=[]
for k in ['japanese','european','chinese']:
    v=np.asarray(Image.open(R+f'v15/chars/char_v15_{k}.png').convert('RGBA')).astype(int)
    c=np.asarray(Image.open(f'comp6_{k}.png').convert('RGBA')).astype(int)
    v13=np.asarray(Image.open(R+f'v13/chars/char_v13_{k}.png').convert('RGBA')).astype(int)
    vp=np.zeros_like(c); vp[40:]=v
    def sh(a,bg=(236,228,206)):
        im=Image.fromarray(a.clip(0,255).astype(np.uint8),'RGBA'); b=Image.new('RGBA',im.size,bg+(255,)); b.alpha_composite(im)
        return b.convert('RGB').crop((0,0,a.shape[1],int(a.shape[0]*0.42)))
    rows.append([sh(vp),sh(c)])
W=sum(t.width+6 for r in rows for t in r); H=max(t.height for r in rows for t in r)
o=Image.new('RGB',(W,H),'white'); x=0
for r in rows:
    for t in r: o.paste(t,(x,0)); x+=t.width+6
o.save('insp31.png'); print(o.size)

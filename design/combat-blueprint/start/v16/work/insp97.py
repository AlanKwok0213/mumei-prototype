
from PIL import Image
import numpy as np, cv2
R='/workspace/mumei-combat-blueprint/start/'
def load(p): return np.asarray(Image.open(p).convert('RGBA')).astype(int)
ims=[]
for k in ['japanese','european','chinese']:
    c=load(f'comp15_{k}.png')
    w=np.load(f'p6_wa_{k}.npy').astype(int)
    v=load(R+f'v15/chars/char_v15_{k}.png'); vp=np.zeros_like(c); vp[40:]=v
    diff=(np.abs(c-vp).sum(2)>30)
    # changed pixels that are skin-like in c
    skin=(c[...,0]>120)&(c[...,0]>c[...,2]+45)&(c[...,1]>70)&(c[...,1]<c[...,0]-15)&(c[...,3]>100)
    m=diff&skin
    m[330:]=False
    vis=np.zeros(c.shape[:2]+(3,),np.uint8)
    al=c[...,3:4]/255
    vis=(c[...,:3]*al+np.array([255,0,255])*(1-al)).astype(np.uint8)
    vis[m]=(0,255,0)
    print(k,'changed skinlike head',m.sum())
    ims.append(Image.fromarray(vis[:330]).resize((vis.shape[1]*2,660),Image.NEAREST))
o=Image.new('RGB',(sum(i.width for i in ims),660)); x=0
for i in ims: o.paste(i,(x,0)); x+=i.width
o.save('insp97.png')

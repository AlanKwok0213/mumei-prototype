
from PIL import Image
import numpy as np, cv2
R='/workspace/mumei-combat-blueprint/start/'
cells=[]
for k in ['japanese','european','chinese']:
    v=np.asarray(Image.open(R+f'v15/chars/char_v15_{k}.png').convert('RGBA')).astype(int)
    c=np.asarray(Image.open(f'comp6_{k}.png').convert('RGBA')).astype(int)
    wa=np.load(f'p6_wa_{k}.npy')
    vp=np.zeros_like(c); vp[40:]=v
    H,W=c.shape[:2]
    hood=np.load(f'p6_hood_{k}.npy'); opening=np.load(f'p6_open_{k}.npy')
    yy=np.arange(H)[:,None]*np.ones((1,W))
    rgb=c[...,:3]; sat=rgb.max(2)-rgb.min(2)
    # cloth-like: saturated
    cloth=sat>45
    src=hood & cloth
    # include hood outline ink: dark pixels in hood adjacent to cloth
    dark=rgb.max(2)<70
    src_ink=hood & ~cloth & (cv2.dilate(src.astype(np.uint8),np.ones((5,5),np.uint8))>0)
    src=src|src_ink
    np.save(f'src7_{k}.npy',src)
    al=c[...,3:]/255
    vis=(c[...,:3]*al+np.array([255,0,255])*(1-al)).astype(np.uint8)
    vis2=vis.copy()
    vis2[hood]=[0,255,0]
    vis2[hood & ~src]=[255,0,0]
    h=int(H*0.30)
    cells.append(Image.fromarray(vis2[:h]).resize((W*2,h*2),Image.NEAREST))
    print(k,'hood',hood.sum(),'src',src.sum(),'hood not cloth',(hood&~src).sum())
o=Image.new('RGB',(sum(c.width+6 for c in cells),max(c.height for c in cells)),'white'); x=0
for c in cells: o.paste(c,(x,0)); x+=c.width+6
o.save('insp29.png')

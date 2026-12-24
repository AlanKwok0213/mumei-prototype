
from PIL import Image
import numpy as np, cv2
R='/workspace/mumei-combat-blueprint/start/'
cells=[]
for k in ['japanese','european','chinese']:
    v=np.asarray(Image.open(R+f'v15/chars/char_v15_{k}.png').convert('RGBA')).astype(int)
    c=np.asarray(Image.open(f'comp6_{k}.png').convert('RGBA')).astype(int)
    vp=np.zeros_like(c); vp[40:]=v
    d=(np.abs(c-vp).sum(2)>30)
    d[int(c.shape[0]*0.32):]=False
    al=c[...,3:]/255
    vis=c[...,:3]*al+np.array([255,0,255])*(1-al)
    vis[d]=vis[d]*0.4+np.array([0,255,0])*0.6
    h=int(c.shape[0]*0.32)
    im=Image.fromarray(vis[:h].clip(0,255).astype(np.uint8)); cells.append(im.resize((im.width*2,h*2)))
o=Image.new('RGB',(sum(c.width+6 for c in cells),max(c.height for c in cells)),'white'); x=0
for c in cells: o.paste(c,(x,0)); x+=c.width+6
o.save('insp28.png')

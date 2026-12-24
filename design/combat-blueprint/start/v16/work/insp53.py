
from PIL import Image
import numpy as np, cv2
def load(p): return np.asarray(Image.open(p).convert('RGBA')).astype(np.float32)
for k in ['european','chinese']:
    c=load(f'comp7_{k}.png')
    g=cv2.cvtColor(c[...,:3].astype(np.uint8),cv2.COLOR_RGB2GRAY)
    # top-hat to find thin bright strands on dark
    k1=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9))
    th=cv2.morphologyEx(g,cv2.MORPH_TOPHAT,k1)
    dark=g<90
    strand=(th>12)&dark&(c[...,3]>200)
    strand[int(0.22*c.shape[0]):]=False
    print(k,strand.sum())
    vis=c.copy(); vis[strand]=[0,255,0,255]
    al=vis[...,3:]/255; t=vis[...,:3]*al+np.array([255,0,255])*(1-al)
    im=Image.fromarray(t.clip(0,255).astype(np.uint8)).crop((0,0,c.shape[1],int(0.25*c.shape[0]))); im=im.resize((im.width*2,im.height*2)); im.save(f'insp53_{k}.png')

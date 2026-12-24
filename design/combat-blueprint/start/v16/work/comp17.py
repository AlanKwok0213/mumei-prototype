
from PIL import Image
import numpy as np, cv2, sys
sys.path.insert(0,'../../v15/work')
from defringe import defringe
for k in ['chinese','european','japanese']:
    w=np.load(f'p6_wa_{k}.npy').astype(int)
    c=np.asarray(Image.open(f'comp16_{k}.png').convert('RGBA')).astype(int)
    ys,xs=np.nonzero(c[...,3]>10); top=ys.min()
    band=np.zeros(c.shape[:2],bool); band[:top+110]=True
    dbg=cv2.distanceTransform((w[...,3]<128).astype(np.uint8),cv2.DIST_L2,3)
    lum=c[...,:3].mean(2)
    hair=(c[...,3]>0)&band&(dbg>1.5)&(lum<110)
    hair=cv2.dilate(hair.astype(np.uint8),np.ones((3,3),np.uint8)).astype(bool)&band&(dbg>0.8)&(c[...,3]>0)
    # include faint neighbours of removed hair that are outside silhouette
    print(k,'removed',hair.sum())
    c[hair]=0
    Image.fromarray(c.astype(np.uint8),'RGBA').save(f'comp17_{k}.png')
    defringe(f'comp17_{k}.png', f'comp17df_{k}.png')

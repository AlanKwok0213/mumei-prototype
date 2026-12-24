
from PIL import Image
import numpy as np, cv2
R='/workspace/mumei-combat-blueprint/start/'
def load(p): return np.asarray(Image.open(p).convert('RGBA')).astype(np.float32)
for k,src in [('japanese','comp6'),('european','comp7'),('chinese','comp7')]:
    c=load(f'{src}_{k}.png'); H,W=c.shape[:2]
    v=load(R+f'v15/chars/char_v15_{k}.png'); vp=np.zeros_like(c); vp[40:]=v
    for name,a in [('comp',c),('v15',vp)]:
        head=a[:int(0.3*H)]
        A=head[...,3]; rgb=head[...,:3]
        semi=(A>20)&(A<230)
        mag=((rgb[...,0]+rgb[...,2])/2-rgb[...,1]>15)
        print(k,name,'semi',int(semi.sum()),'semi&mag',int((semi&mag).sum()), 'mean rgb semi', rgb[semi].mean(0).round(1).tolist() if semi.any() else None)

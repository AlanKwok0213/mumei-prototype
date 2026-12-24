
from PIL import Image
import numpy as np, cv2
R='/workspace/mumei-combat-blueprint/start/'
def load(p): return np.asarray(Image.open(p).convert('RGBA')).astype(int)
for k,cur in [('japanese','comp11_japanese.png'),('european','comp13_european.png'),('chinese','comp9_chinese.png')]:
    c=load(cur); al=c[...,3]
    # background = alpha<10 connected to border
    bg=(al<10).astype(np.uint8)
    n,lab=cv2.connectedComponents(bg)
    border=set(np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]])))
    border.discard(0)
    outerbg=np.isin(lab,list(border))
    holes=bg.astype(bool)&~outerbg
    near_outer=cv2.dilate(outerbg.astype(np.uint8),np.ones((5,5),np.uint8)).astype(bool)
    semi=(al>0)&(al<250)
    print(k,'holes',holes.sum(),'interior semi',(semi&~near_outer).sum(),'semi total',semi.sum())
    n,lab,st,_=cv2.connectedComponentsWithStats(holes.astype(np.uint8))
    for i in np.argsort(-st[1:,4])[:6]+1:
        print('   hole',st[i].tolist())
    n,lab,st,_=cv2.connectedComponentsWithStats((semi&~near_outer).astype(np.uint8))
    for i in np.argsort(-st[1:,4])[:6]+1:
        print('   isemi',st[i].tolist())

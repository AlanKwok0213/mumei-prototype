
from PIL import Image
import numpy as np, cv2
R='/workspace/mumei-combat-blueprint/start/'
cells=[]
for k in ['japanese','european','chinese']:
    wa=np.load(f'wa_{k}.npy'); H,W=wa.shape[:2]
    rgb=wa[...,:3]; A=wa[...,3]
    hsv=cv2.cvtColor(rgb.clip(0,255).astype(np.uint8),cv2.COLOR_RGB2HSV).astype(int)
    al=A/255
    vis=rgb*al[...,None]+np.array([170,170,170])*(1-al[...,None])
    h=int(H*0.27)
    # classify
    cls=np.zeros_like(vis)
    V=hsv[...,2]; S=hsv[...,1]; Hh=hsv[...,0]
    opq=A>128
    dark=opq&(V<60)
    skin=opq&(Hh>=3)&(Hh<=25)&(S>40)&(V>=90)&(rgb[...,0]>rgb[...,2]+30)
    cloth=opq&~dark&~skin
    cls[A<=128]=[255,0,255]
    cls[dark]=[20,20,20]
    cls[skin]=[230,170,120]
    cls[cloth]=[60,160,255]
    semi=(A>10)&(A<=128); cls[semi]=[255,255,0]
    cells.append(Image.fromarray(vis[:h].clip(0,255).astype(np.uint8)).resize((W*2,h*2)))
    cells.append(Image.fromarray(cls[:h].astype(np.uint8)).resize((W*2,h*2),Image.NEAREST))
o=Image.new('RGB',(sum(c.width+6 for c in cells),max(c.height for c in cells)),'white'); x=0
for c in cells: o.paste(c,(x,0)); x+=c.width+6
o.save('insp12.png'); print(o.size)

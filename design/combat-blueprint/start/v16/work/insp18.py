
from PIL import Image
import numpy as np, cv2
cells=[]
for k in ['european','chinese']:
    wa=np.load(f'wap_{k}.npy'); H,W=wa.shape[:2]
    rgb=wa[...,:3]; A=wa[...,3]
    al=A/255
    vis=rgb*al[...,None]+np.array([255,0,255])*(1-al[...,None])
    im=Image.fromarray(vis.clip(0,255).astype(np.uint8)).crop((150,60,320,270))
    cells.append(im.resize((im.width*4,im.height*4),Image.NEAREST))
o=Image.new('RGB',(sum(c.width+6 for c in cells),max(c.height for c in cells)),'white'); x=0
for c in cells: o.paste(c,(x,0)); x+=c.width+6
o.save('insp18.png')

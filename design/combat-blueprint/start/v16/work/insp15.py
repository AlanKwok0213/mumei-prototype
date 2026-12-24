
from PIL import Image
import numpy as np, cv2
cells=[]
for k in ['japanese','european','chinese']:
    wa=np.load(f'wap_{k}.npy'); H,W=wa.shape[:2]
    rgb=wa[...,:3].clip(0,255).astype(np.uint8); A=wa[...,3]
    lab=cv2.cvtColor(rgb,cv2.COLOR_RGB2LAB).astype(int)
    hsv=cv2.cvtColor(rgb,cv2.COLOR_RGB2HSV).astype(int)
    h=int(H*0.28)
    vis=np.zeros((h,W,3),np.uint8)
    # colour by lab a and b
    vis[...,0]=np.clip((lab[:h,:,1]-128)*4+128,0,255)
    vis[...,1]=np.clip((lab[:h,:,2]-128)*3+128,0,255)
    vis[...,2]=lab[:h,:,0]
    vis[A[:h]<128]=[255,0,255]
    im=Image.fromarray(vis); cells.append(im.resize((W*2,h*2),Image.NEAREST))
    # stats samples
    print(k)
o=Image.new('RGB',(sum(c.width+6 for c in cells),max(c.height for c in cells)),'white'); x=0
for c in cells: o.paste(c,(x,0)); x+=c.width+6
o.save('insp15.png')

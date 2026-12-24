
from PIL import Image
import numpy as np, cv2
cells=[]
for k in ['japanese','european','chinese']:
    wa=np.load(f'wap_{k}.npy'); H,W=wa.shape[:2]
    rgb=wa[...,:3]; A=wa[...,3]
    V=rgb.max(2)
    h=int(H*0.28)
    # find top
    ys=np.where((A[:h]>128).any(1))[0]; top=ys[0]
    cols=np.where(A[top+8]>128)[0]; cx=(cols.min()+cols.max())//2
    print(k,'top',top,'cx',cx)
    vis=np.zeros((H,W,3),np.uint8)
    dark=(V<70)&(A>100)
    vis[:]= (rgb*0.5+80).clip(0,255).astype(np.uint8)
    vis[dark]=[255,0,0]
    vis[A<100]=[255,0,255]
    # flood from seed
    img=rgb.clip(0,255).astype(np.uint8).copy()
    ff=np.zeros((H+2,W+2),np.uint8)
    # barriers: dark or transparent
    barrier=dark | (A<100)
    ff[1:-1,1:-1][barrier]=1
    seed=(cx, top+10)
    print(' seed px', rgb[seed[1],seed[0]], 'barrier', barrier[seed[1],seed[0]])
    mask=ff.copy()
    cv2.floodFill(img, mask, seed, (0,255,0), (18,18,18),(18,18,18), cv2.FLOODFILL_FIXED_RANGE|8|(255<<8))
    filled=mask[1:-1,1:-1]==255
    print(' filled', filled.sum())
    vis[filled]=vis[filled]*0.4+np.array([0,255,0])*0.6
    im=Image.fromarray(vis[:h]); cells.append(im.resize((W*2,h*2),Image.NEAREST))
o=Image.new('RGB',(sum(c.width+6 for c in cells),max(c.height for c in cells)),'white'); x=0
for c in cells: o.paste(c,(x,0)); x+=c.width+6
o.save('insp16.png')

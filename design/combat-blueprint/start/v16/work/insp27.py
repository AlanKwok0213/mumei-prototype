
from PIL import Image
import numpy as np, cv2
cells=[]
for k in ['japanese','european','chinese']:
    wa=np.load(f'p6_wa_{k}.npy'); H,W=wa.shape[:2]
    rgb=wa[...,:3].clip(0,255).astype(np.uint8); A=wa[...,3]
    V=rgb.max(2)
    h=int(H*0.30)
    ys=np.where((A[:h]>128).any(1))[0]; top=ys[0]
    cols=np.where(A[top+8]>128)[0]; cx=(cols.min()+cols.max())//2
    dark=((V<72)&(A>100))
    barrier=dark|(A<100)
    # restrict barrier to head zone? no
    img=rgb.copy()
    mask=np.zeros((H+2,W+2),np.uint8)
    mask[1:-1,1:-1][barrier]=1
    # also block below yc
    mask[1+int(H*0.32):, :]=1
    seed=(int(cx), int(top+10))
    cv2.floodFill(img, mask, seed, (0,255,0), (60,60,60),(60,60,60), cv2.FLOODFILL_FIXED_RANGE|8|(255<<8))
    filled=mask[1:-1,1:-1]==255
    # include dark outline pixels adjacent to filled, that are not mask? later
    np.save(f'ff_{k}.npy',filled)
    al=A/255
    vis=wa[...,:3]*al[...,None]+np.array([255,0,255])*(1-al[...,None])
    vis[filled]=vis[filled]*0.45+np.array([0,255,0])*0.55
    im=Image.fromarray(vis[:h].clip(0,255).astype(np.uint8)); cells.append(im.resize((W*2,h*2)))
    print(k,filled.sum())
o=Image.new('RGB',(sum(c.width+6 for c in cells),max(c.height for c in cells)),'white'); x=0
for c in cells: o.paste(c,(x,0)); x+=c.width+6
o.save('insp27.png')

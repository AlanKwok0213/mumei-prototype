
import numpy as np, cv2
for k in ['japanese','european','chinese']:
    wa=np.load(f'wap_{k}.npy'); H,W=wa.shape[:2]
    rgb=wa[...,:3]; A=wa[...,3]
    hsv=cv2.cvtColor(rgb.clip(0,255).astype(np.uint8),cv2.COLOR_RGB2HSV).astype(int)
    # print a coarse grid of head area
    print('=====',k,W,H)
    step=12
    for y in range(0,int(H*0.3),step):
        row=''
        for x in range(0,W,step):
            if A[y,x]<128: row+='.. '; continue
            row+=f'{hsv[y,x,0]:02d} '
        print(f'{y:4d} '+row)
    print('sat')
    for y in range(0,int(H*0.3),step*2):
        row=''
        for x in range(0,W,step):
            if A[y,x]<128: row+='.. '; continue
            row+=f'{hsv[y,x,1]//10:1d}{hsv[y,x,2]//100:1d} '
        print(f'{y:4d} '+row)

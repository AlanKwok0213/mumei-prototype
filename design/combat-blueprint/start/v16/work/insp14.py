
import numpy as np, cv2
R='/workspace/mumei-combat-blueprint/start/'
for k in ['european','chinese','japanese']:
    wa=np.load(f'wap_{k}.npy'); H,W=wa.shape[:2]
    b=np.asarray(Image.open(R+f'v15/chars/char_v15_{k}.png').convert('RGBA')).astype(int) if False else None
    rgb=wa[...,:3]; A=wa[...,3]
    hsv=cv2.cvtColor(rgb.clip(0,255).astype(np.uint8),cv2.COLOR_RGB2HSV).astype(int)
    lab=cv2.cvtColor(rgb.clip(0,255).astype(np.uint8),cv2.COLOR_RGB2LAB).astype(int)
    print('==',k)
    step=10
    for y in range(40,int(H*0.27),step):
        row=''
        for x in range(0,W,step):
            if A[y,x]<128: row+='... '; continue
            row+=f'{hsv[y,x,0]:02d}{lab[y,x,1]-128:+03d}'[0:3]+' '
        print(y,row)

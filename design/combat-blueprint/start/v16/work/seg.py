
from PIL import Image
import numpy as np, cv2
R='/workspace/mumei-combat-blueprint/start/'
def load(p): return np.asarray(Image.open(p).convert('RGBA')).astype(np.float32)
def mask13(a):
    rgb=a[...,:3]; A=a[...,3]; H=a.shape[0]
    dark=((rgb.max(2)<42)&(A>200)).astype(np.uint8); dark[int(H*0.24):]=0
    dark=cv2.morphologyEx(dark,cv2.MORPH_OPEN,np.ones((5,5),np.uint8))
    n,lab,st,_=cv2.connectedComponentsWithStats(dark,8)
    i=1+np.argmax(st[1:,4]); mk=(lab==i).astype(np.uint8)
    inv=1-mk; m2=np.zeros((mk.shape[0]+2,mk.shape[1]+2),np.uint8)
    cv2.floodFill(inv,m2,(0,0),0)
    return (mk|inv).astype(np.uint8)
for k in ['japanese','european','chinese']:
    a=load(R+f'v13/chars/char_v13_{k}.png')
    mk=mask13(a)
    M=np.load(f'eye_{k}.npy')
    b=load(R+f'v15/chars/char_v15_{k}.png')
    wmk=cv2.warpAffine(mk,M,(b.shape[1],b.shape[0]),flags=cv2.INTER_LINEAR)
    np.save(f'mk13_{k}.npy',wmk)
    wa=np.load(f'wa_{k}.npy')
    # v15 mask: dark, but hair is dark too. Use region near eyes
    rgb=b[...,:3]; A=b[...,3]
    dark=((rgb.max(2)<50)&(A>200)).astype(np.uint8)
    print(k,'v13 mask warped bbox', cv2.boundingRect((wmk>0.5).astype(np.uint8)))

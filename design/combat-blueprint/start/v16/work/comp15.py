
from PIL import Image
import numpy as np, cv2
from scipy import ndimage
R='/workspace/mumei-combat-blueprint/start/'
def load(p): return np.asarray(Image.open(p).convert('RGBA')).astype(np.float32)
for k in ['japanese','european','chinese']:
    base=load(f'comp14_{k}.png')
    w=load_w=np.load(f'p6_wa_{k}.npy').astype(np.float32)
    v=load(R+f'v15/chars/char_v15_{k}.png'); vp=np.zeros_like(base); vp[40:]=v
    op=np.load(f'p6_open_{k}.npy')
    # filled opening
    opf=ndimage.binary_fill_holes(cv2.morphologyEx(op.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))>0)
    region=cv2.dilate(opf.astype(np.uint8),np.ones((3,3),np.uint8)).astype(bool)
    # restrict to where wa is dark-ish (mask) or where base is mask-dark; include wa mask edge
    wmx=w[...,:3].max(2)
    m13=region&(wmx<90)&(w[...,3]>100)
    m13=ndimage.binary_fill_holes(m13)
    # smooth alpha of mask from wa darkness
    a=cv2.GaussianBlur(m13.astype(np.float32),(0,0),0.7)
    out=base.copy()
    for ch in range(4):
        out[...,ch]=base[...,ch]*(1-a)+w[...,ch]*a
    # eyes from v15
    lum=vp[...,:3].mean(2)
    ys,xs=np.where(opf)
    yb0,yb1=ys.min(),ys.max()
    band=np.zeros_like(opf); band[yb0:yb0+int(0.62*(yb1-yb0))]=True
    eyec=(lum>60)&(vp[...,3]>200)&band&cv2.dilate(m13.astype(np.uint8),np.ones((3,3),np.uint8)).astype(bool)
    # keep components near bright cores
    core=(vp[...,:3].min(2)>190)&band
    near=cv2.dilate(core.astype(np.uint8),np.ones((9,9),np.uint8)).astype(bool)
    eye=eyec&near
    eye=cv2.morphologyEx(eye.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((3,3),np.uint8)).astype(bool)
    ea=cv2.GaussianBlur(eye.astype(np.float32),(0,0),0.6)
    for ch in range(3):
        out[...,ch]=out[...,ch]*(1-ea)+vp[...,ch]*ea
    print(k,'mask',m13.sum(),'eye',eye.sum(),'core',core.sum())
    Image.fromarray(out.clip(0,255).astype(np.uint8),'RGBA').save(f'comp15_{k}.png')
    np.save(f'c15_m13_{k}.npy',m13)

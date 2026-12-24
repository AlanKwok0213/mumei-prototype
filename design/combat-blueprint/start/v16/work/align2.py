
from PIL import Image, ImageDraw
import numpy as np, cv2
R='/workspace/mumei-combat-blueprint/start/'
def load(v,k): return np.asarray(Image.open(R+f'{v}/chars/char_{v}_{k}.png').convert('RGBA')).astype(np.float32)
def comp(x,bg=(150,150,150)):
    al=x[...,3:]/255; return (x[...,:3]*al+np.array(bg)*(1-al))
cells=[]
for k,hf in [('japanese',0.36),('european',0.30),('chinese',0.32)]:
    a=load('v13',k); b=load('v15',k)
    ga=cv2.cvtColor(comp(a).astype(np.uint8),cv2.COLOR_RGB2GRAY).astype(np.float32)/255
    gb=cv2.cvtColor(comp(b).astype(np.uint8),cv2.COLOR_RGB2GRAY).astype(np.float32)/255
    # restrict to head+shoulders region in v15 coords
    H=b.shape[0]; y1=int(H*hf)
    s0=b.shape[0]/a.shape[0]
    warp=np.array([[s0,0,0],[0,s0,0]],np.float32)
    crit=(cv2.TERM_CRITERIA_EPS|cv2.TERM_CRITERIA_COUNT,1000,1e-8)
    gb=gb[int(H*0.10):y1,:].copy(); ga=ga.copy()
    try:
        cc,warp=cv2.findTransformECC(gb,ga,warp,cv2.MOTION_AFFINE,crit,None,5)
    except cv2.error as e:
        print('err',e); cc=0
    print(k,round(cc,4),np.round(warp,4).tolist())
    np.save(f'warph_{k}.npy',warp)
    wa=cv2.warpAffine(a,warp,(b.shape[1],b.shape[0]),flags=cv2.INTER_LINEAR)
    ca=comp(wa); cb=comp(b)
    blend=(0.5*ca+0.5*cb).astype(np.uint8)
    h=y1
    for im in [cb[:h].astype(np.uint8), ca[:h].astype(np.uint8), blend[:h]]:
        cells.append(Image.fromarray(im).resize((int(b.shape[1]*420/h),420)))
W=sum(c.width+8 for c in cells); o=Image.new('RGB',(W,420),(255,255,255))
x=0
for c in cells: o.paste(c,(x,0)); x+=c.width+8
o.save('align2.png')

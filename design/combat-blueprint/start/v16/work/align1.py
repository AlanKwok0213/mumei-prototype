
from PIL import Image, ImageDraw
import numpy as np, cv2
R='/workspace/mumei-combat-blueprint/start/'
def load(v,k): return np.asarray(Image.open(R+f'{v}/chars/char_{v}_{k}.png').convert('RGBA')).astype(np.float32)
def comp(x,bg=(150,150,150)):
    al=x[...,3:]/255; return (x[...,:3]*al+np.array(bg)*(1-al))
cells=[]
for k in ['japanese','european','chinese']:
    a=load('v13',k); b=load('v15',k)
    ga=cv2.cvtColor(comp(a).astype(np.uint8),cv2.COLOR_RGB2GRAY).astype(np.float32)/255
    gb=cv2.cvtColor(comp(b).astype(np.uint8),cv2.COLOR_RGB2GRAY).astype(np.float32)/255
    # mask upper region: use rows 0..0.35H only for alignment? include shoulders
    s0=b.shape[0]/a.shape[0]
    warp=np.array([[s0,0,0],[0,s0,0]],np.float32)
    crit=(cv2.TERM_CRITERIA_EPS|cv2.TERM_CRITERIA_COUNT,500,1e-7)
    try:
        cc,warp=cv2.findTransformECC(gb,ga,warp,cv2.MOTION_AFFINE,crit,None,5)
    except cv2.error as e:
        print('err',e); cc=0
    print(k,cc,warp.tolist(), a.shape, b.shape)
    wa=cv2.warpAffine(a,warp,(b.shape[1],b.shape[0]),flags=cv2.INTER_LINEAR)
    np.save(f'warp_{k}.npy',warp)
    ca=comp(wa); cb=comp(b)
    blend=(0.5*ca+0.5*cb).astype(np.uint8)
    h=int(b.shape[0]*0.36)
    for im in [cb[:h].astype(np.uint8), ca[:h].astype(np.uint8), blend[:h]]:
        s=400/h; cells.append(Image.fromarray(im).resize((int(b.shape[1]*s),400)))
    # diff of alpha-free full body too
W=sum(c.width+8 for c in cells); o=Image.new('RGB',(W,400),(255,255,255))
x=0
for c in cells: o.paste(c,(x,0)); x+=c.width+8
o.save('align1.png')

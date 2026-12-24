
from PIL import Image
import numpy as np, cv2, sys
R='/workspace/mumei-combat-blueprint/start/'
def load(v,k): return np.asarray(Image.open(R+f'{v}/chars/char_{v}_{k}.png').convert('RGBA')).astype(np.float32)
def comp(x,bg=(150,150,150)):
    al=x[...,3:]/255; return (x[...,:3]*al+np.array(bg)*(1-al))
pref=sys.argv[1]
cells=[]
for k,hf in [('japanese',0.36),('european',0.30),('chinese',0.32)]:
    a=load('v13',k); b=load('v15',k)
    M=np.load(f'{pref}_{k}.npy')
    wa=cv2.warpAffine(a,M,(b.shape[1],b.shape[0]),flags=cv2.INTER_LINEAR)
    ca=comp(wa); cb=comp(b)
    blend=(0.5*ca+0.5*cb).astype(np.uint8)
    # checker: alternate
    h=int(b.shape[0]*hf)
    for im in [cb[:h].astype(np.uint8), ca[:h].astype(np.uint8), blend[:h]]:
        cells.append(Image.fromarray(im).resize((int(b.shape[1]*560/h),560)))
    # full body blend downscaled
    fb=(0.5*ca+0.5*cb).astype(np.uint8)
    cells.append(Image.fromarray(fb).resize((int(b.shape[1]*560/b.shape[0]),560)))
W=sum(c.width+8 for c in cells); o=Image.new('RGB',(W,560),(255,255,255))
x=0
for c in cells: o.paste(c,(x,0)); x+=c.width+8
o.save(f'ov_{pref}.png')

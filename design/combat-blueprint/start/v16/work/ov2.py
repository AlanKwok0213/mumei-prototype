
from PIL import Image
import numpy as np, cv2, sys
R='/workspace/mumei-combat-blueprint/start/'
def load(v,k): return np.asarray(Image.open(R+f'{v}/chars/char_{v}_{k}.png').convert('RGBA')).astype(np.float32)
def comp(x,bg=(150,150,150)):
    al=x[...,3:]/255; return (x[...,:3]*al+np.array(bg)*(1-al))
pref=sys.argv[1]
rows=[]
for k,hf in [('japanese',0.36),('european',0.30),('chinese',0.32)]:
    a=load('v13',k); b=load('v15',k)
    M=np.load(f'{pref}_{k}.npy')
    wa=cv2.warpAffine(a,M,(b.shape[1],b.shape[0]),flags=cv2.INTER_LINEAR)
    ca=comp(wa); cb=comp(b)
    blend=(0.5*ca+0.5*cb).astype(np.uint8)
    h=int(b.shape[0]*hf)
    row=[]
    for im in [cb[:h].astype(np.uint8), ca[:h].astype(np.uint8), blend[:h]]:
        row.append(Image.fromarray(im))
    rows.append(row)
W=max(sum(c.width+8 for c in r) for r in rows); H=sum(max(c.height for c in r)+8 for r in rows)
o=Image.new('RGB',(W,H),(255,255,255)); y=0
for r in rows:
    x=0
    for c in r: o.paste(c,(x,y)); x+=c.width+8
    y+=max(c.height for c in r)+8
o.save(f'ov2_{pref}.png'); print(o.size)

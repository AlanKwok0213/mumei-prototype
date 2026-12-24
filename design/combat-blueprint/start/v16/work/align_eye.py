
from PIL import Image
import numpy as np, cv2
R='/workspace/mumei-combat-blueprint/start/'
def load(v,k): return np.asarray(Image.open(R+f'{v}/chars/char_{v}_{k}.png').convert('RGBA')).astype(np.float32)
def comp(x,bg=(150,150,150)):
    al=x[...,3:]/255; return (x[...,:3]*al+np.array(bg)*(1-al))
E={'japanese':([(201,105),(239,107)],[(211.8,98.5),(253.8,102.2)]),
   'european':([(207,95),(246,97)],[(225.5,107.0),(269.4,111.1)]),
   'chinese':([(194,98),(236,100)],[(201.2,116.5),(245.1,120.6)])}
rows=[]
for k,(src,dst) in E.items():
    src=np.float32(src); dst=np.float32(dst)
    M,_=cv2.estimateAffinePartial2D(src,dst)
    print(k,np.round(M,4).tolist(), 'scale', round(float(np.hypot(M[0,0],M[0,1])),3))
    np.save(f'eye_{k}.npy',M)
    a=load('v13',k); b=load('v15',k)
    wa=cv2.warpAffine(a,M,(b.shape[1],b.shape[0]),flags=cv2.INTER_LINEAR)
    np.save(f'wa_{k}.npy',wa)
    ca=comp(wa); cb=comp(b)
    blend=(0.5*ca+0.5*cb).astype(np.uint8)
    h=int(b.shape[0]*0.36)
    rows.append([Image.fromarray(cb[:h].astype(np.uint8)),Image.fromarray(ca[:h].astype(np.uint8)),Image.fromarray(blend[:h]), Image.fromarray(blend).resize((int(b.shape[1]*h/b.shape[0]),h))])
W=max(sum(c.width+8 for c in r) for r in rows); H=sum(max(c.height for c in r)+8 for r in rows)
o=Image.new('RGB',(W,H),(255,255,255)); y=0
for r in rows:
    x=0
    for c in r: o.paste(c,(x,y)); x+=c.width+8
    y+=max(c.height for c in r)+8
o.save('align_eye.png'); print(o.size)

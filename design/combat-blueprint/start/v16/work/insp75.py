
from PIL import Image
import numpy as np
R='/workspace/mumei-combat-blueprint/start/'
def load(p): return np.asarray(Image.open(p).convert('RGBA')).astype(np.uint8)
def comp(a,bg):
    al=a[...,3:4].astype(float)/255
    return (a[...,:3]*al+np.array(bg)*(1-al)).astype(np.uint8)
rows=[]
jobs=[('japanese','comp11_japanese.png',(120,60,300,260)),('european','comp13_european.png',(80,40,320,260)),('chinese','comp9_chinese.png',(80,40,320,260))]
for k,cur,b in jobs:
    c=load(cur); w=np.load(f'p6_wa_{k}.npy').astype(np.uint8)
    x0,y0,x1,y1=b
    rows.append([comp(w,(255,0,255))[y0:y1,x0:x1],comp(c,(255,0,255))[y0:y1,x0:x1],comp(c,(235,235,225))[y0:y1,x0:x1],comp(c,(25,25,30))[y0:y1,x0:x1]])
S=3
H=sum(r[0].shape[0] for r in rows)*S; W=max(sum(t.shape[1] for t in r) for r in rows)*S
out=Image.new('RGB',(W,H)); y=0
for r in rows:
    x=0
    for t in r:
        im=Image.fromarray(t); im=im.resize((im.width*S,im.height*S),Image.NEAREST)
        out.paste(im,(x,y)); x+=im.width
    y+=r[0].shape[0]*S
out.save('insp75.png'); print(out.size)

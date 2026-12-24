
from PIL import Image, ImageDraw
import numpy as np
R='/workspace/mumei-combat-blueprint/start/'
def load(p): return np.asarray(Image.open(p).convert('RGBA')).astype(np.uint8)
def comp(a,bg):
    al=a[...,3:4].astype(float)/255
    return (a[...,:3]*al+np.array(bg)*(1-al)).astype(np.uint8)
tiles=[]
for k,cur in [('japanese','comp11_japanese.png'),('european','comp13_european.png'),('chinese','comp9_chinese.png')]:
    c=load(cur); w=np.load(f'p6_wa_{k}.npy').astype(np.uint8)
    v=load(R+f'v15/chars/char_v15_{k}.png'); vp=np.zeros_like(c); vp[40:]=v
    for img in (vp,w,c):
        t=comp(img,(255,0,255))[0:300,:340]
        tiles.append(t)
S=2
ims=[Image.fromarray(t).resize((340*S,300*S),Image.NEAREST) for t in tiles]
W=340*S; H=300*S
out=Image.new('RGB',(W*3,H*3))
for i,im in enumerate(ims): out.paste(im,((i%3)*W,(i//3)*H))
out.save('insp74.png'); print(out.size)

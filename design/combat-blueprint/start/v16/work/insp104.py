
from PIL import Image
import numpy as np
def load(p): return np.asarray(Image.open(p).convert('RGBA')).astype(np.uint8)
def comp(a,bg):
    al=a[...,3:4].astype(float)/255
    return (a[...,:3]*al+np.array(bg)*(1-al)).astype(np.uint8)
ims=[]
for k in ['japanese','european','chinese']:
    c=load(f'comp16_{k}.png')
    row=np.concatenate([comp(c,(255,0,255)),comp(c,(235,235,225)),comp(c,(20,20,25))],1)
    im=Image.fromarray(row)
    im.thumbnail((1500,1300))
    ims.append(im)
W=sum(i.width for i in ims); H=max(i.height for i in ims)
o=Image.new('RGB',(W,H)); x=0
for i in ims: o.paste(i,(x,0)); x+=i.width
o.save('insp104.png'); print(o.size)

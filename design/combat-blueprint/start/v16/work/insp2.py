
from PIL import Image
import numpy as np
R='/workspace/mumei-combat-blueprint/start/'
def load(p): return np.asarray(Image.open(p).convert('RGBA')).astype(int)
def headcx(a):
    al=a[...,3]>20; rows=al[:int(a.shape[0]*0.06)]; xs=np.where(rows.any(0))[0]; return (xs.min()+xs.max())//2
def C(a,cx,y0,y1,hw,bg,sc=2):
    im=Image.fromarray(a.astype(np.uint8),'RGBA'); b=Image.new('RGBA',im.size,bg+(255,)); b.alpha_composite(im)
    c=b.convert('RGB').crop((cx-hw,y0,cx+hw,y1)); return c.resize((c.width*sc,c.height*sc),Image.LANCZOS)
rows=[]
for k in ['japanese','european','chinese']:
    a15=load(R+f'v15/chars/char_v15_{k}.png'); a13=load(R+f'v13/chars/char_v13_{k}.png')
    c4=load(f'comp4_{k}.png'); wa=load(f'wa_{k}.png')
    h=int(a15.shape[0]*0.27)
    rows.append([C(a15,headcx(a15),0,h,150,(255,0,255)),C(c4,headcx(a15),0,h,150,(255,0,255)),C(wa,headcx(a15),0,h,150,(255,0,255)),C(a13,headcx(a13),0,int(a13.shape[0]*0.27),140,(255,0,255))])
W=max(sum(c.width+6 for c in r) for r in rows); H=sum(max(c.height for c in r)+6 for r in rows)
o=Image.new('RGB',(W,H),(90,90,90)); y=0
for r in rows:
    x=0
    for c in r: o.paste(c,(x,y)); x+=c.width+6
    y+=max(c.height for c in r)+6
o.save('insp2.png'); print(o.size)


from PIL import Image
import numpy as np, cv2
R='/workspace/mumei-combat-blueprint/start/'
def load(p): return np.asarray(Image.open(p).convert('RGBA')).astype(int)
ims=[]
for k,cur in [('japanese','comp11_japanese.png'),('european','comp13_european.png'),('chinese','comp9_chinese.png')]:
    c=load(cur); w=np.load(f'p6_wa_{k}.npy').astype(int)
    al=c[...,3]
    vis=np.zeros(c.shape[:2]+(3,),np.uint8)
    vis[al==0]=(255,255,255)
    vis[(al>0)&(al<128)]=(255,0,0)
    vis[(al>=128)&(al<250)]=(255,160,0)
    vis[al>=250]=(30,30,30)
    ims.append(Image.fromarray(vis[:420]).resize((vis.shape[1],420)))
W=sum(i.width for i in ims)
o=Image.new('RGB',(W,420)); x=0
for i in ims: o.paste(i,(x,0)); x+=i.width
o.save('insp84.png')

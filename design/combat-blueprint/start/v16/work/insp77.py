
from PIL import Image
import numpy as np, cv2
def load(p): return np.asarray(Image.open(p).convert('RGBA')).astype(int)
outs=[]
for k,cur in [('japanese','comp11_japanese.png'),('european','comp13_european.png'),('chinese','comp9_chinese.png')]:
    c=load(cur)
    r,g,b,al=c[...,0],c[...,1],c[...,2],c[...,3]
    pur=(r>g+25)&(b>g+25)&(al>0)
    vis=np.full(c.shape[:2]+(3,),255,np.uint8)
    vis[al>0]=(40,40,40)
    vis[(al>0)&(al<250)]=(120,120,255)
    vis[pur]=(255,0,0)
    op=np.load(f'p6_open_{k}.npy')
    e=cv2.morphologyEx(op.astype(np.uint8),cv2.MORPH_GRADIENT,np.ones((3,3),np.uint8))>0
    vis[e]=(0,200,0)
    outs.append(Image.fromarray(vis[:360,:420]).resize((840,720)))
    print(k,'purple in opening-boundary band', (pur & cv2.dilate(e.astype(np.uint8),np.ones((5,5),np.uint8)).astype(bool)).sum())
o=Image.new('RGB',(2520,720))
for i,im in enumerate(outs): o.paste(im,(840*i,0))
o.save('insp77.png')

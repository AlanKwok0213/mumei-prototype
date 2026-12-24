
from PIL import Image, ImageDraw
import numpy as np, cv2
R='/workspace/mumei-combat-blueprint/start/'
cells=[]
for k in ['japanese','european','chinese']:
  for v in ['v13','v15']:
    x=np.asarray(Image.open(R+f'{v}/chars/char_{v}_{k}.png').convert('RGBA')).astype(int)
    rgb=x[...,:3]; al=x[...,3:]/255.0
    im=Image.fromarray((rgb*al+np.array([150,150,150])*(1-al)).astype(np.uint8))
    H=x.shape[0]
    c=im.crop((100,0,340,int(H*0.26))) if k!='japanese' else im.crop((120,0,340,int(H*0.26)))
    ox=100 if k!='japanese' else 120
    s=2.2; c=c.resize((int(c.width*s),int(c.height*s))); d=ImageDraw.Draw(c)
    for gx in range(ox//20*20, ox+c.width, 20):
        X=int((gx-ox)*s); d.line([(X,0),(X,c.height)],fill=(255,60,60) if gx%40 else (255,0,0))
        d.text((X+1,1),str(gx),fill=(255,0,0))
    for gy in range(0, 400, 20):
        Y=int(gy*s); d.line([(0,Y),(c.width,Y)],fill=(80,80,255))
        d.text((1,Y+1),str(gy),fill=(0,0,255))
    cells.append(c)
W=max(sum(c.width+6 for c in cells[i:i+2]) for i in (0,2,4)); Hh=sum(max(c.height for c in cells[i:i+2])+6 for i in (0,2,4))
o=Image.new('RGB',(W,Hh),(255,255,255)); y=0
for i in (0,2,4):
    x=0
    for c in cells[i:i+2]: o.paste(c,(x,y)); x+=c.width+6
    y+=max(c.height for c in cells[i:i+2])+6
o.save('featview.png'); print(o.size)

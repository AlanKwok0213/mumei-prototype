
from PIL import Image, ImageDraw
import numpy as np
R='/workspace/mumei-combat-blueprint/start/'
cells=[]
for k in ['japanese','european','chinese']:
  for v in ['v13','v15']:
    x=np.asarray(Image.open(R+f'{v}/chars/char_{v}_{k}.png').convert('RGBA')).astype(np.float32)
    al=x[...,3:]/255; im=Image.fromarray((x[...,:3]*al+np.array([150,150,150])*(1-al)).astype(np.uint8))
    h=int(im.height*0.34); c=im.crop((0,0,im.width,h))
    s=600/h; c=c.resize((int(c.width*s),600)); d=ImageDraw.Draw(c)
    # grid every 20 original px
    for gx in range(0,im.width,20):
        X=int(gx*s); d.line([(X,0),(X,600)],fill=(255,0,0) if gx%100==0 else (255,120,120),width=1)
        if gx%100==0: d.text((X+2,2),str(gx),fill=(255,0,0))
    for gy in range(0,h,20):
        Y=int(gy*s); d.line([(0,Y),(c.width,Y)],fill=(0,0,255) if gy%100==0 else (120,120,255),width=1)
        if gy%100==0: d.text((2,Y+2),str(gy),fill=(0,0,255))
    cells.append(c)
W=sum(c.width+6 for c in cells); o=Image.new('RGB',(W,600),(255,255,255)); x=0
for c in cells: o.paste(c,(x,0)); x+=c.width+6
o.save('grid.png')

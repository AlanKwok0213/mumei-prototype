
from PIL import Image, ImageDraw
import numpy as np
R='/workspace/mumei-combat-blueprint/start/'
cells=[]
for k,box in [('japanese',(120,0,320,320)),('european',(120,0,320,260)),('chinese',(110,0,310,280))]:
    x=np.asarray(Image.open(R+f'v13/chars/char_v13_{k}.png').convert('RGBA')).astype(np.float32)
    al=x[...,3:]/255; im=Image.fromarray((x[...,:3]*al+np.array([150,150,150])*(1-al)).astype(np.uint8))
    c=im.crop(box); s=2; c=c.resize((c.width*s,c.height*s)); d=ImageDraw.Draw(c)
    for gx in range(box[0]//10*10, box[2], 10):
        X=(gx-box[0])*s; d.line([(X,0),(X,c.height)],fill=(255,0,0) if gx%50==0 else (230,150,150))
        if gx%50==0: d.text((X+1,1),str(gx),fill=(255,0,0))
    for gy in range(0, box[3], 10):
        Y=gy*s; d.line([(0,Y),(c.width,Y)],fill=(0,0,255) if gy%50==0 else (150,150,230))
        if gy%50==0: d.text((1,Y+1),str(gy),fill=(0,0,255))
    cells.append(c)
W=sum(c.width+6 for c in cells); H=max(c.height for c in cells)
o=Image.new('RGB',(W,H),(255,255,255)); x=0
for c in cells: o.paste(c,(x,0)); x+=c.width+6
o.save('headcrop13.png')

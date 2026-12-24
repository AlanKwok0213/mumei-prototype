
from PIL import Image, ImageDraw
import numpy as np
R='/workspace/mumei-combat-blueprint/start/'
cells=[]
for k,box in [('japanese',(170,80,270,135)),('european',(180,70,275,125)),('chinese',(165,70,260,130))]:
    x=np.asarray(Image.open(R+f'v13/chars/char_v13_{k}.png').convert('RGBA')).astype(np.float32)
    al=x[...,3:]/255; im=Image.fromarray((x[...,:3]*al+np.array([150,150,150])*(1-al)).astype(np.uint8))
    c=im.crop(box); s=6; c=c.resize((c.width*s,c.height*s),Image.NEAREST); d=ImageDraw.Draw(c)
    for gx in range(box[0],box[2],5):
        X=(gx-box[0])*s; d.line([(X,0),(X,c.height)],fill=(255,0,0) if gx%10==0 else (120,40,40))
        if gx%10==0: d.text((X+2,2),str(gx),fill=(255,80,80))
    for gy in range(box[1]//5*5,box[3],5):
        Y=(gy-box[1])*s; d.line([(0,Y),(c.width,Y)],fill=(0,0,255) if gy%10==0 else (40,40,120))
        if gy%10==0: d.text((2,Y+2),str(gy),fill=(100,100,255))
    cells.append(c)
W=max(c.width for c in cells); H=sum(c.height+6 for c in cells)
o=Image.new('RGB',(W,H),(255,255,255)); y=0
for c in cells: o.paste(c,(0,y)); y+=c.height+6
o.save('eyez.png')

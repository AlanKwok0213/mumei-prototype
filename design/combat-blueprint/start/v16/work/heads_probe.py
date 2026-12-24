
from PIL import Image, ImageDraw
import numpy as np
R='/workspace/mumei-combat-blueprint/start/'
def load(v,k):
    x=np.asarray(Image.open(R+f'{v}/chars/char_{v}_{k}.png').convert('RGBA')).astype(np.float32)
    al=x[...,3:]/255; return (x[...,:3]*al+np.array([150,150,150])*(1-al)).astype(np.uint8)
cells=[]
for k in ['japanese','european','chinese']:
  for v in ['v13','v15']:
    im=Image.fromarray(load(v,k)); h=int(im.height*0.32)
    c=im.crop((0,0,im.width,h)); s=380/h; c=c.resize((int(c.width*s),380))
    cells.append((v+' '+k[:2],c))
W=sum(c.width+8 for _,c in cells); o=Image.new('RGB',(W,410),(255,255,255)); d=ImageDraw.Draw(o)
x=0
for lab,c in cells: o.paste(c,(x,30)); d.text((x+4,8),lab,fill=(0,0,0)); x+=c.width+8
o.save('heads_probe.png')

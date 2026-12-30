
from PIL import Image, ImageDraw
import numpy as np
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
v6=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_collar_v6try.png').convert('RGBA'))
bg=np.full(v6.shape[:2]+(3,),245,np.uint8)
al=v6[...,3:4].astype(np.float32)/255
comp=(v6[...,:3].astype(np.float32)*al+bg*(1-al)).astype(np.uint8)
box=(318,144,340,160)
x0,y0,x1,y1=box
im=Image.fromarray(comp[y0:y1,x0:x1]).resize(((x1-x0)*20,(y1-y0)*20), Image.NEAREST)
d=ImageDraw.Draw(im)
for x in range(x0,x1):
    px=(x-x0)*20
    d.line([(px,0),(px,im.height)], fill=(255,0,0))
    d.text((px+1,1), str(x), fill=(150,0,0))
for y in range(y0,y1):
    py=(y-y0)*20
    d.line([(0,py),(im.width,py)], fill=(0,0,255))
    d.text((1,py+1), str(y), fill=(0,0,150))
im.save(base+'collar_pants_fix/_work/view/v6end.png')
print('alpha')
for y in range(148,156):
    print(y, [(x,int(v6[y,x,3]), v6[y,x,:3].tolist()) for x in range(321,328)])

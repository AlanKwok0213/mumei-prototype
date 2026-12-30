
from PIL import Image, ImageDraw
import numpy as np
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
src=Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB')
box=(318,144,340,160)
x0,y0,x1,y1=box
im=src.crop(box).resize(((x1-x0)*20,(y1-y0)*20), Image.NEAREST)
d=ImageDraw.Draw(im)
for x in range(x0,x1):
    px=(x-x0)*20
    d.line([(px,0),(px,im.height)], fill=(255,0,0))
    d.text((px+1,1), str(x), fill=(150,0,0))
for y in range(y0,y1):
    py=(y-y0)*20
    d.line([(0,py),(im.width,py)], fill=(0,0,255))
    d.text((1,py+1), str(y), fill=(0,0,150))
im.save(base+'collar_pants_fix/_work/view/srcend.png')

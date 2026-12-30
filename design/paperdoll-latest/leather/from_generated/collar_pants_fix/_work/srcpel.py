
import os
os.chdir('/workspace/paperdoll_1228/leather_parts_1230/from_generated')
from PIL import Image, ImageDraw
import numpy as np
src=Image.open('collar_fix/_work/src_on_jerkin.png').convert('RGB')
box=(300,270,480,540)
c=src.crop(box).resize((360,540), Image.NEAREST)
d=ImageDraw.Draw(c)
for x in range(box[0], box[2], 10):
    X=(x-box[0])*2
    d.line([(X,0),(X,c.height)], fill=(255,0,255))
    d.text((X+1,1), str(x), fill=(255,0,255))
for y in range(box[1], box[3], 10):
    Y=(y-box[1])*2
    d.line([(0,Y),(c.width,Y)], fill=(0,255,255))
    d.text((1,Y+1), str(y), fill=(0,180,180))
c.save('collar_pants_fix/_work/view/src_pel_grid2.png')

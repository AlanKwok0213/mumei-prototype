import numpy as np
from PIL import Image, ImageDraw
def grid(im, box, scale, step=5):
    c=im.crop(box).resize(((box[2]-box[0])*scale,(box[3]-box[1])*scale), Image.NEAREST).convert('RGB')
    d=ImageDraw.Draw(c)
    for x in range(box[0], box[2], step):
        X=(x-box[0])*scale
        d.line([(X,0),(X,c.height)], fill=(255,0,255) if x%10==0 else (0,120,120))
        if x%10==0: d.text((X+1,1),str(x),fill=(255,0,0))
    for y in range(box[1], box[3], step):
        Y=(y-box[1])*scale
        d.line([(0,Y),(c.width,Y)], fill=(255,0,255) if y%10==0 else (0,120,120))
        if y%10==0: d.text((1,Y+1),str(y),fill=(255,0,0))
    return c
def flat(path):
    im=Image.open(path).convert('RGBA')
    b=Image.new('RGBA', im.size, (190,190,190,255))
    b.alpha_composite(im)
    return b.convert('RGB')
grid(Image.open('collar_fix/_work/src_on_jerkin.png').convert('RGB'), (310,270,470,430), 4).save('collar_pants_fix/_work/src_pel_grid.png')
grid(flat('parts/leather_trousers_pelvis_briefs.png'), (310,270,470,430), 4).save('collar_pants_fix/_work/pel_grid.png')
# body briefs and thighs
for name in ['briefs','thL','thR']:
    pass
import os
print(os.listdir('/workspace/paperdoll_1228/self_rig_inplace_run/v23/parts'))


import numpy as np
from PIL import Image, ImageDraw
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB'))
v6=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_collar_v6try.png').convert('RGBA'))
bg=np.full(src.shape,235,np.uint8)
a=v6[...,3:4].astype(np.float32)/255.0
comp=(v6[...,:3].astype(np.float32)*a+bg*(1-a)).astype(np.uint8)
def grid(rgb, box, scale, path):
    x0,y0,x1,y1=box
    im=Image.fromarray(rgb[y0:y1,x0:x1]).resize(((x1-x0)*scale,(y1-y0)*scale), Image.NEAREST)
    d=ImageDraw.Draw(im)
    for x in range(x0,x1):
        if x%2==0:
            px=(x-x0)*scale
            d.line([(px,0),(px,im.height)], fill=(255,0,0))
            d.text((px+1,1), str(x), fill=(160,0,0))
    for y in range(y0,y1):
        if y%2==0:
            py=(y-y0)*scale
            d.line([(0,py),(im.width,py)], fill=(0,0,255))
            d.text((1,py+1), str(y), fill=(0,0,160))
    im.save(path)
grid(src,(320,148,346,164),18, base+'collar_pants_fix/_work/view/low_src.png')
grid(comp,(320,148,346,164),18, base+'collar_pants_fix/_work/view/low_v6.png')

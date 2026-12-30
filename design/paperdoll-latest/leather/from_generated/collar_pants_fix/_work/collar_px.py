
import numpy as np
from PIL import Image, ImageDraw
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB'))
v5=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_collar_v5.png').convert('RGBA'))
print('src', src.shape, 'v5', v5.shape)

def grid(rgb, box, scale, path, alpha=None):
    x0,y0,x1,y1=box
    crop=rgb[y0:y1, x0:x1].copy()
    im=Image.fromarray(crop).resize(((x1-x0)*scale, (y1-y0)*scale), Image.NEAREST)
    d=ImageDraw.Draw(im)
    for x in range(x0, x1):
        if x%5==0:
            px=(x-x0)*scale
            d.line([(px,0),(px,im.height)], fill=(255,0,0) if x%10==0 else (255,160,160))
            if x%10==0:
                d.text((px+1,1), str(x), fill=(180,0,0))
    for y in range(y0, y1):
        if y%5==0:
            py=(y-y0)*scale
            d.line([(0,py),(im.width,py)], fill=(0,0,255) if y%10==0 else (160,160,255))
            if y%10==0:
                d.text((1,py+1), str(y), fill=(0,0,160))
    im.save(path)

grid(src, (312,132,372,180), 8, base+'collar_pants_fix/_work/view/src_near_grid.png')
bg=np.full_like(src, 235)
a=v5[...,3:4]/255.0
comp=(v5[...,:3]*a + bg*(1-a)).astype(np.uint8)
grid(comp, (312,132,372,180), 8, base+'collar_pants_fix/_work/view/v5_near_grid.png')
grid(src, (392,130,456,196), 8, base+'collar_pants_fix/_work/view/src_far_grid.png')
grid(comp, (392,130,456,196), 8, base+'collar_pants_fix/_work/view/v5_far_grid.png')
print('saved grids')

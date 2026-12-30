
import numpy as np
from PIL import Image, ImageDraw
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB'))
hk=np.array(Image.open(base+'collar_pants_fix/_work/hkf_00.png').convert('RGB'))
# find posed jerkin position by comparing? just crop generously
def grid(arr, y0, x0, scale=4):
    im=Image.fromarray(arr).resize((arr.shape[1]*scale, arr.shape[0]*scale), Image.NEAREST)
    d=ImageDraw.Draw(im)
    h,w=arr.shape[:2]
    for x in range((x0//10)*10, x0+w, 10):
        px=(x-x0)*scale
        d.line([(px,0),(px,im.height)], fill=(255,0,255))
        d.text((px+1,1), str(x), fill=(255,0,0))
    for y in range((y0//10)*10, y0+h, 10):
        py=(y-y0)*scale
        d.line([(0,py),(im.width,py)], fill=(255,0,255))
        d.text((1,py+1), str(y), fill=(255,0,0))
    return np.array(im)
# assembled torso
Image.fromarray(hk[100:340, 320:520]).resize((400,480), Image.NEAREST).save(base+'collar_pants_fix/_work/view/asm_torso0.png')
Image.fromarray(src[110:340, 290:470]).resize((360,460), Image.NEAREST).save(base+'collar_pants_fix/_work/view/src_torso.png')

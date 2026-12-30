
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
mask=np.load(base+'collar_pants_fix/_work/leather_mask.npy').astype(bool)
v5=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_collar_v5.png').convert('RGBA'))
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB'))
vm=v5[...,3]>20

def paint(m, path, box):
    img=np.full(m.shape+(3,), 240, np.uint8)
    img[m]=(90,55,30)
    y0,y1,x0,x1=box
    Image.fromarray(img).crop((x0,y0,x1,y1)).resize(((x1-x0)*6,(y1-y0)*6), Image.NEAREST).save(path)

paint(mask, base+'collar_pants_fix/_work/view/mask_near.png', (128,190,310,380))
paint(vm, base+'collar_pants_fix/_work/view/v5_near_mask.png', (128,190,310,380))

# overlay diff
img=src.copy()
# mark source leather missing from v5 in red, v5 extra in blue
miss=mask & ~vm
extra=vm & ~mask
img[miss]=(255,0,0)
img[extra]=(0,80,255)
Image.fromarray(img).crop((310,125,450,210)).resize((700,425), Image.NEAREST).save(base+'collar_pants_fix/_work/view/collar_diff.png')
print('near miss', int(miss[128:190,310:380].sum()), 'near extra', int(extra[128:190,310:380].sum()))
print('far miss', int(miss[128:200,390:455].sum()), 'far extra', int(extra[128:200,390:455].sum()))

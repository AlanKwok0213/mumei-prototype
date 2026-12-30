
import numpy as np
from PIL import Image
from scipy import ndimage
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB'))
v5=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_collar_v5.png').convert('RGBA'))
vm=v5[...,3]>40
edge=vm & ~ndimage.binary_erosion(vm)
img=src.copy()
img[edge]=(0,255,0)
Image.fromarray(img).crop((312,130,450,205)).resize((828,450), Image.NEAREST).save(base+'collar_pants_fix/_work/view/edge_on_src.png')
print('ok')

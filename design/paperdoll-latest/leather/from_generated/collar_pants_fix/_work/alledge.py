
import numpy as np
from PIL import Image
from scipy import ndimage
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
hk=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_hk.png').convert('RGBA'))
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB'))
rest=np.array(Image.open(base+'collar_pants_fix/_work/view/rest_hk_ov.png').convert('RGB'))
op=hk[...,3]>40
bd=op & ~ndimage.binary_erosion(op)
vis=src.copy(); vis[bd]=[255,0,0]
visr=rest.copy(); visr[bd]=[0,180,255]
row=np.concatenate([vis[125:325,310:455], np.full((200,3,3),0,np.uint8), visr[125:325,310:455]],1)
Image.fromarray(row).resize((row.shape[1]*3,row.shape[0]*3), Image.NEAREST).save(base+'collar_pants_fix/_work/view/alledge.png')

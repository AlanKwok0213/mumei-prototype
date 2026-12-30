
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
def comp(im):
    bg=np.full(im.shape[:2]+(3,),235,np.uint8)
    al=im[...,3:4].astype(np.float32)/255
    return (im[...,:3].astype(np.float32)*al+bg*(1-al)).astype(np.uint8)
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB'))
names=['jerkin_collar_v6try.png','short_T.png','short_U.png','short_W.png']
parts=[src[144:170,314:346]]
for n in names:
    im=np.array(Image.open(base+'collar_pants_fix/_work/'+n).convert('RGBA'))
    parts.append(comp(im)[144:170,314:346])
gap=np.full((26,2,3),80,np.uint8)
row=parts[0]
for p in parts[1:]:
    row=np.concatenate([row,gap,p],axis=1)
Image.fromarray(row).resize((row.shape[1]*8,row.shape[0]*8), Image.NEAREST).save(base+'collar_pants_fix/_work/view/shortview.png')

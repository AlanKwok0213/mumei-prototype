
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
v6=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_collar_v6try.png').convert('RGBA'))
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB'))
al=v6[...,3]>0
edge=np.zeros_like(al)
edge[1:] |= al[1:]!=al[:-1]
edge[:-1] |= al[:-1]!=al[1:]
edge[:,1:] |= al[:,1:]!=al[:,:-1]
edge[:,:-1] |= al[:,:-1]!=al[:,1:]
ov=src.copy()
ov[edge]=(255,0,0)
box=(314,140,350,170)
x0,y0,x1,y1=box
Image.fromarray(ov[y0:y1,x0:x1]).resize(((x1-x0)*10,(y1-y0)*10), Image.NEAREST).save(base+'collar_pants_fix/_work/view/ovtip.png')

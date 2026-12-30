
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/collar_pants_fix/_work/view/'
im=np.array(Image.open(base+'cmpwhole.png').convert('RGB'))
print(im.shape)
# 2x scaled, 4 panels
h,w=im.shape[:2]
pw=(w-3*8)//4
print('pw', pw)
def crop(panel, y0,y1,x0,x1):
    xoff=panel*(pw+8)
    return im[y0:y1, xoff+x0:xoff+x1]
# coordinates in scaled image: source crop was (120,300)-(330,460) scaled 2
# so local y = (y-120)*2, x=(x-300)*2
def box(y0,y1,x0,x1):
    return (y0-120)*2,(y1-120)*2,(x0-300)*2,(x1-300)*2
for name,b in [('collar',(130,200,315,445)),('arm',(175,250,310,370)),('side',(180,320,310,450)),('hem',(250,330,320,450))]:
    y0,y1,x0,x1=box(*b)
    parts=[crop(i,y0,y1,x0,x1) for i in range(4)]
    gap=np.full((parts[0].shape[0],4,3),0,np.uint8)
    row=parts[0]
    for p in parts[1:]:
        row=np.concatenate([row,gap,p],1)
    Image.fromarray(row).save(base+f'cmpz_{name}.png')
print('saved')


import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
v6=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_collar_v6try.png').convert('RGBA'))

def paint(im, pts, color):
    for y,x in pts:
        im[y,x,:3]=color
        im[y,x,3]=255

# leather colors sampled from tip
c_dark=(62,43,32)
c_mid=(78,58,46)
c_edge=(90,68,52)

cands={}
# A: thicken end downward slightly, rounded
a=v6.copy()
paint(a, [(154,324),(154,325),(154,326)], c_mid)
paint(a, [(155,326),(155,327)], c_dark)
cands['A']=a

# B: rounded cap at the end, slightly taller, corners softened
b=v6.copy()
paint(b, [(154,323),(154,324),(154,325)], c_mid)
paint(b, [(153,322)], c_edge)  # maybe too left
cands['B']=b

# C: round by extending lower edge of tongue to the right and down, connecting
c=v6.copy()
paint(c, [(154,324),(154,325),(154,326),(154,327),(154,328)], c_mid)
paint(c, [(153,326),(153,327),(153,328),(153,329),(153,330)], c_mid)
cands['C']=c

# D: blunt the point by removing leftmost and rounding
d=v6.copy()
d[153,323,3]=0
d[152,323,3]=0
cands['D']=d

# E: rounded outer end curving down and right, fuller
e=v6.copy()
paint(e, [(154,324),(154,325),(154,326),(154,327)], c_mid)
paint(e, [(155,326),(155,327),(155,328),(155,329)], c_dark)
paint(e, [(154,328),(153,329),(153,330),(153,331),(154,329)], c_mid)
cands['E']=e

def comp(im):
    bg=np.full(im.shape[:2]+(3,),235,np.uint8)
    al=im[...,3:4].astype(np.float32)/255
    return (im[...,:3].astype(np.float32)*al+bg*(1-al)).astype(np.uint8)

src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB'))
box=(318,144,348,164)
x0,y0,x1,y1=box
parts=[src[y0:y1,x0:x1], comp(v6)[y0:y1,x0:x1]]
names=['src','v6']
for k,im in cands.items():
    parts.append(comp(im)[y0:y1,x0:x1])
    names.append(k)
    Image.fromarray(im).save(base+f'collar_pants_fix/_work/round_{k}.png')
gap=np.full((y1-y0,2,3),140,np.uint8)
row=parts[0]
for p in parts[1:]:
    row=np.concatenate([row,gap,p],axis=1)
Image.fromarray(row).resize((row.shape[1]*7,row.shape[0]*7), Image.NEAREST).save(base+'collar_pants_fix/_work/view/roundtry.png')
print(names)

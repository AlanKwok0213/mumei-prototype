
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
v6=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_collar_v6try.png').convert('RGBA'))

def paint(im, pts, color):
    for y,x in pts:
        im[y,x,:3]=color
        im[y,x,3]=255

c_mid=(74,54,40)
c_dark=(58,40,28)
c_lite=(96,72,54)

# F: curve the tongue down and right as a continuous rounded end
f=v6.copy()
paint(f, [(153,326),(153,327),(153,328)], c_lite)
paint(f, [(154,324),(154,325),(154,326),(154,327),(154,328),(154,329)], c_mid)
paint(f, [(155,326),(155,327),(155,328),(155,329),(155,330)], c_dark)
paint(f, [(156,328),(156,329),(156,330),(156,331)], c_dark)
cands={'F':f}

# G: shorter rounded curve, end blunt
g=v6.copy()
paint(g, [(153,326),(153,327)], c_lite)
paint(g, [(154,324),(154,325),(154,326),(154,327),(154,328)], c_mid)
paint(g, [(155,325),(155,326),(155,327),(155,328)], c_dark)
cands['G']=g

# H: rounded end that turns down at the tip itself
h=v6.copy()
paint(h, [(154,323),(154,324),(154,325),(154,326)], c_mid)
paint(h, [(155,324),(155,325),(155,326),(155,327)], c_dark)
paint(h, [(153,326),(154,327)], c_lite)
cands['H']=h

def comp(im):
    bg=np.full(im.shape[:2]+(3,),235,np.uint8)
    al=im[...,3:4].astype(np.float32)/255
    return (im[...,:3].astype(np.float32)*al+bg*(1-al)).astype(np.uint8)

src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB'))
box=(316,142,350,166)
x0,y0,x1,y1=box
parts=[src[y0:y1,x0:x1], comp(v6)[y0:y1,x0:x1]]
for k,im in cands.items():
    parts.append(comp(im)[y0:y1,x0:x1])
    Image.fromarray(im).save(base+f'collar_pants_fix/_work/round_{k}.png')
gap=np.full((y1-y0,2,3),140,np.uint8)
row=parts[0]
for p in parts[1:]:
    row=np.concatenate([row,gap,p],axis=1)
Image.fromarray(row).resize((row.shape[1]*8,row.shape[0]*8), Image.NEAREST).save(base+'collar_pants_fix/_work/view/round2.png')


import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
def comp(im):
    bg=np.full(im.shape[:2]+(3,),235,np.uint8)
    al=im[...,3:4].astype(np.float32)/255
    return (im[...,:3].astype(np.float32)*al+bg*(1-al)).astype(np.uint8)
v6=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_collar_v6try.png').convert('RGBA'))
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB'))

def paint(m, pts):
    for y,x,a,col in pts:
        if a==0:
            m[y,x,3]=0
        else:
            m[y,x,:3]=col
            m[y,x,3]=a
    return m

dark=(58,40,30)
edge=(42,30,22)
# E: bend tip downward into a rounded end, remove horizontal point
E=v6.copy()
paint(E,[
    (152,323,0,dark),(153,323,0,dark),
    (153,324,255,dark),(154,324,255,dark),(154,325,255,dark),
    (155,325,230,dark),(155,326,255,dark),(155,327,255,dark),
    (156,327,200,edge),(156,328,220,dark),
])
# F: rounded outer end, thicker, curved
F=v6.copy()
paint(F,[
    (152,323,0,dark),
    (153,323,200,dark),(154,323,180,dark),
    (154,324,255,dark),(155,324,200,dark),(155,325,240,dark),
    (156,326,200,dark),(156,327,220,dark),
    (157,328,160,dark),(157,329,180,dark),
])
# G: keep tip but add rounded lower outer rim close to collar, leather
G=v6.copy()
paint(G,[
    (154,323,255,edge),(154,324,255,dark),
    (155,324,230,edge),(155,325,255,dark),(155,326,255,dark),
    (156,326,210,edge),(156,327,240,dark),(156,328,240,dark),
    (157,328,180,edge),(157,329,220,dark),(157,330,220,dark),
    (158,330,160,edge),(158,331,200,dark),(158,332,200,dark),
])
cands=[E,F,G]
for n,im in zip('EFG', cands):
    Image.fromarray(im).save(base+f'collar_pants_fix/_work/turn_{n}.png')
box=(312,140,355,172)
x0,y0,x1,y1=box
parts=[src[y0:y1,x0:x1], comp(v6)[y0:y1,x0:x1]]+[comp(im)[y0:y1,x0:x1] for im in cands]
gap=np.full((y1-y0,2,3),80,np.uint8)
row=parts[0]
for p in parts[1:]:
    row=np.concatenate([row,gap,p],axis=1)
Image.fromarray(row).resize((row.shape[1]*7,row.shape[0]*7), Image.NEAREST).save(base+'collar_pants_fix/_work/view/turntip.png')

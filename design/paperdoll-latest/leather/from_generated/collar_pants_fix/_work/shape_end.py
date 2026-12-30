
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
def comp(im):
    bg=np.full(im.shape[:2]+(3,),235,np.uint8)
    al=im[...,3:4].astype(np.float32)/255
    return (im[...,:3].astype(np.float32)*al+bg*(1-al)).astype(np.uint8)
v6=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_collar_v6try.png').convert('RGBA'))
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB'))

def apply(spec):
    m=v6.copy()
    for y,x,a,col in spec:
        if a==0:
            m[y,x,3]=0
        else:
            m[y,x,:3]=col
            m[y,x,3]=a
    return m

dark=(62,44,32)
mid=(90,66,50)
# A: round the tip by lowering left end and filling a small curve, no long tail
A=apply([
    (152,323,180,dark),(153,323,220,dark),
    (154,324,220,dark),(154,325,200,mid),
    (155,326,160,mid),(155,327,180,dark),
])
# B: cut thin tip, round thicker end
B=apply([
    (152,323,0,dark),(153,323,0,dark),(151,324,0,dark),
    (152,324,255,dark),(153,324,255,dark),(153,325,255,dark),
    (154,325,180,dark),(154,326,200,dark),
])
# C: extend outer edge down from tip along a curve toward armhole, leather colored, short
C=apply([
    (154,323,255,dark),(154,324,255,dark),
    (155,324,255,dark),(155,325,255,dark),(155,326,220,dark),
    (156,326,230,dark),(156,327,230,dark),(156,328,200,dark),
    (157,328,220,dark),(157,329,220,dark),(157,330,180,dark),
    (158,330,200,dark),(158,331,200,dark),(158,332,160,dark),
    (159,332,180,dark),(159,333,180,dark),
    (160,334,160,dark),(160,335,160,dark),
])
# D: shorter outer curve
D=apply([
    (154,323,240,dark),(154,324,255,dark),
    (155,325,230,dark),(155,326,230,dark),
    (156,327,210,dark),(156,328,210,dark),
    (157,329,180,dark),(157,330,180,dark),
])
cands=[A,B,C,D]
for n,im in zip('ABCD', cands):
    Image.fromarray(im).save(base+f'collar_pants_fix/_work/shape_{n}.png')
box=(312,140,360,175)
x0,y0,x1,y1=box
parts=[src[y0:y1,x0:x1], comp(v6)[y0:y1,x0:x1]]+[comp(im)[y0:y1,x0:x1] for im in cands]
gap=np.full((y1-y0,2,3),80,np.uint8)
row=parts[0]
for p in parts[1:]:
    row=np.concatenate([row,gap,p],axis=1)
Image.fromarray(row).resize((row.shape[1]*6,row.shape[0]*6), Image.NEAREST).save(base+'collar_pants_fix/_work/view/shape_end.png')

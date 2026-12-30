
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
def comp(im):
    bg=np.full(im.shape[:2]+(3,),235,np.uint8)
    al=im[...,3:4].astype(np.float32)/255
    return (im[...,:3].astype(np.float32)*al+bg*(1-al)).astype(np.uint8)
v6=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_collar_v6try.png').convert('RGBA'))
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB'))

def edit(cuts, adds):
    m=v6.copy()
    for y,x in cuts:
        m[y,x,3]=0
    for y,x,a in adds:
        m[y,x,:3]=(68,48,34)
        m[y,x,3]=a
    return m

# V: trim tip and round
v=edit([(152,323),(153,323)], [(153,324,255),(154,325,180),(154,326,120)])
# W2: trim only leftmost and round corner
w=edit([(152,323),(153,323)], [(152,324,255)])
# X: keep tip, round by cutting top point? 
x=edit([(152,323)], [(153,323,255)])
# Y: round end by partial alpha on tip and add small curve connecting to lower edge
y=edit([], [(152,323,200),(153,323,230),(154,324,160),(154,325,200),(155,326,140)])

cands=[v,w,x,y]
box=(314,142,348,164)
x0,y0,x1,y1=box
parts=[src[y0:y1,x0:x1], comp(v6)[y0:y1,x0:x1]]+[comp(im)[y0:y1,x0:x1] for im in cands]
gap=np.full((y1-y0,2,3),80,np.uint8)
row=parts[0]
for im in parts[1:]:
    row=np.concatenate([row,gap,im],axis=1)
Image.fromarray(row).resize((row.shape[1]*7,row.shape[0]*7), Image.NEAREST).save(base+'collar_pants_fix/_work/view/trimround.png')
for name,im in zip('VWXY', cands):
    Image.fromarray(im).save(base+f'collar_pants_fix/_work/trim_{name}.png')

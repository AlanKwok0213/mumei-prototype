
import os, sys
os.chdir('/workspace/paperdoll_1228/leather_parts_1230/from_generated')
sys.path.insert(0,'_work')
import assemble as A
import numpy as np
from PIL import Image
from scipy import ndimage
ORDER_NEW = [
    "uaR","faR","lbrR","haR",
    "briefs","lpel",
    "thR","lthR",
    "shR","lshR",
    "foR","lfoR",
    "torso","ljer",
    "neck","head",
    "shL","lshL",
    "foL","lfoL",
    "thL","lthL",
    "uaL","faL","lbrL","haL",
]
P,L=A.load(); L=dict(L)
hk=np.array(Image.open('collar_pants_fix/_work/jerkin_hk.png').convert('RGBA'))
src=np.array(Image.open('collar_fix/_work/src_on_jerkin.png').convert('RGB')).astype(int)
rest=np.array(Image.open('collar_pants_fix/_work/view/rest_hk_ov.png').convert('RGB')).astype(int)
yy,xx=np.mgrid[0:768,0:768]
op=hk[...,3]>20
# distance outside jerkin
dist=ndimage.distance_transform_edt(~op)
srcbg=(src.min(2)>225) & ((src.max(2)-src.min(2))<18)
rest_not_bg=np.abs(rest-np.array([242,242,242])).sum(2)>28
# side strips: close to jerkin, source background, rest not background, torso height, not far outside
cand=srcbg & rest_not_bg & (~op) & (dist<=12) & (yy>=175) & (yy<=318) & (xx>=310) & (xx<=455)
print('cand', int(cand.sum()))
# exclude armhole interior: holes
holes=ndimage.binary_fill_holes(op)&~op
cand &= ~holes
print('cand no holes', int(cand.sum()))
vis=rest.astype(np.uint8).copy(); vis[cand]=[255,0,0]
Image.fromarray(vis[150:330,305:460]).resize((465,540), Image.NEAREST).save('collar_pants_fix/_work/view/sidecand.png')

j=hk.copy()
# background mask pixels
j[cand,:3]=[242,242,242]
j[cand,3]=255
Image.fromarray(j).save('collar_pants_fix/_work/jerkin_sidemask.png')

L['ljer']=Image.fromarray(j)
ov=np.zeros_like(j); m=(j[...,3]>0)&(xx<384)&(yy<200)&(j[...,0]<235); ov[m]=j[m]
layers=[(n, L[n] if n in L else P[n]) for n in ORDER_NEW]
layers.append(('lcol', Image.fromarray(ov)))
im,c=A.rig.layers.composite(layers,bg=(242,242,242,255))
out=np.array(im.convert('RGB'))
Image.fromarray(out).save('collar_pants_fix/_work/view/rest_sidemask.png')
box=(120,300,330,460)
y0,x0,y1,x1=box
parts=[src.astype(np.uint8)[y0:y1,x0:x1], rest.astype(np.uint8)[y0:y1,x0:x1], out[y0:y1,x0:x1]]
gap=np.full((y1-y0,4,3),20,np.uint8)
row=parts[0]
for p in parts[1:]:
    row=np.concatenate([row,gap,p],1)
Image.fromarray(row).resize((row.shape[1]*2,row.shape[0]*2), Image.NEAREST).save('collar_pants_fix/_work/view/sidemask_cmp.png')

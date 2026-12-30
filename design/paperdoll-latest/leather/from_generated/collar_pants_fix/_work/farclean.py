
import os, sys
os.chdir('/workspace/paperdoll_1228/leather_parts_1230/from_generated')
sys.path.insert(0,'_work')
import assemble as A
import numpy as np
from PIL import Image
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
j=np.array(Image.open('collar_pants_fix/_work/jerkin_sidemask.png').convert('RGBA'))
remove=[(395,151),(396,151),(397,151),(396,152),(397,152),(403,157),(389,163),(390,164),(399,169),(398,170),(399,170),(399,171),(399,172)]
for x,y in remove:
    j[y,x,3]=0
# also isolated component
yy,xx=np.mgrid[0:768,0:768]
Image.fromarray(j).save('collar_pants_fix/_work/jerkin_whole_c.png')
L['ljer']=Image.fromarray(j)
ov=np.zeros_like(j)
mask=(j[...,3]>0)&(xx<384)&(yy<200)&~((j[...,0]>235)&(j[...,1]>235)&(j[...,2]>235))
ov[mask]=j[mask]
layers=[(n, L[n] if n in L else P[n]) for n in ORDER_NEW]
layers.append(('lcol', Image.fromarray(ov)))
im,c=A.rig.layers.composite(layers,bg=(242,242,242,255))
out=np.array(im.convert('RGB'))
Image.fromarray(out).save('collar_pants_fix/_work/view/rest_whole_c.png')
src=np.array(Image.open('collar_fix/_work/src_on_jerkin.png').convert('RGB'))
prev=np.array(Image.open('collar_pants_fix/_work/view/rest_sidemask.png').convert('RGB'))
def comp(im):
    bg=np.full(im.shape[:2]+(3,),40,np.uint8)
    al=im[...,3:4].astype(np.float32)/255
    return (im[...,:3].astype(np.float32)*al+bg*(1-al)).astype(np.uint8)
y0,x0,y1,x1=132,380,185,445
parts=[src[y0:y1,x0:x1], prev[y0:y1,x0:x1], out[y0:y1,x0:x1], comp(j)[y0:y1,x0:x1]]
gap=np.full((y1-y0,3,3),0,np.uint8)
row=parts[0]
for p in parts[1:]:
    row=np.concatenate([row,gap,p],1)
Image.fromarray(row).resize((row.shape[1]*5,row.shape[0]*5), Image.NEAREST).save('collar_pants_fix/_work/view/farclean.png')
y0,x0,y1,x1=120,300,330,460
parts=[src[y0:y1,x0:x1], prev[y0:y1,x0:x1], out[y0:y1,x0:x1]]
gap=np.full((y1-y0,4,3),20,np.uint8)
row=parts[0]
for p in parts[1:]:
    row=np.concatenate([row,gap,p],1)
Image.fromarray(row).resize((row.shape[1]*2,row.shape[0]*2), Image.NEAREST).save('collar_pants_fix/_work/view/whole_c.png')
print('saved')

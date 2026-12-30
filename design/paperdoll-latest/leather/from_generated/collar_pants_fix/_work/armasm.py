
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
j=np.array(Image.open('collar_pants_fix/_work/jerkin_hk.png').convert('RGBA'))
yy,xx=np.mgrid[0:768,0:768]
L['ljer']=Image.fromarray(j)
ov=np.zeros_like(j); m=(j[...,3]>0)&(xx<384)&(yy<200); ov[m]=j[m]
layers=[(n, L[n] if n in L else P[n]) for n in ORDER_NEW]
layers.append(('lcol', Image.fromarray(ov)))
im,c=A.rig.layers.composite(layers,bg=(242,242,242,255))
rest=np.array(im.convert('RGB'))
Image.fromarray(rest).save('collar_pants_fix/_work/view/rest_hk_ov.png')
src=np.array(Image.open('collar_fix/_work/src_on_jerkin.png').convert('RGB'))
def lined(img,y0,x0):
    out=img.copy(); H,W=out.shape[:2]
    for y in range(y0,y0+H):
        if y%10==0: out[y-y0,:]=[255,0,0]
    for x in range(x0,x0+W):
        if x%10==0: out[:,x-x0]=[255,0,0]
    return out
for name,b in [('arm',(175,315,250,380)),('side',(190,315,320,360)),('farside',(160,420,320,455)),('hem',(270,320,325,450))]:
    y0,x0,y1,x1=b
    row=np.concatenate([lined(src[y0:y1,x0:x1],y0,x0), np.full((y1-y0,2,3),0,np.uint8), lined(rest[y0:y1,x0:x1],y0,x0)],1)
    Image.fromarray(row).resize((row.shape[1]*4,row.shape[0]*4), Image.NEAREST).save(f'collar_pants_fix/_work/view/asmz_{name}.png')
print('ok')

import numpy as np, cv2
from PIL import Image
j=np.array(Image.open('parts/leather_jerkin_torso.png').convert('RGBA'))
w=np.array(Image.open('collar_fix/_work/src_on_jerkin.png').convert('RGB'))
H,W=j.shape[:2]
# tighter far collar, avoid neck skin on inner-left and shoulder skin on outer-right
poly=np.array([
 [397,145],[405,147],[414,150],[423,153],[429,156],
 [432,160],[432,168],[428,173],[420,174],[412,173],
 [406,170],[403,165],[401,159],[398,152],[397,147]
], np.int32)
mask=np.zeros((H,W),np.uint8)
cv2.fillPoly(mask,[poly],255)
yy,xx=np.mgrid[0:H,0:W]
out=j.copy()
zone=(xx>=394)&(xx<=436)&(yy>=140)&(yy<=173)
out[zone & (mask==0), 3]=0
sel=mask>0
# drop source pixels that are skin-like inside polygon
wi=w.astype(int)
lum=wi.mean(2)
skin=(lum>145)&(wi[...,0]>wi[...,2]+8)
use=sel & ~skin
out[sel,3]=0
out[use,:3]=w[use]
out[use,3]=255
# if skin holes inside polygon, fill from nearby? report
print('skin in poly', int((sel&skin).sum()), 'poly', int(sel.sum()))
Image.fromarray(out).save('collar_fix/_work/jerkin_poly3.png')
bg=np.zeros((H,W,3),np.uint8); bg[:]=210
al=out[...,3:4]/255.0
vis=(out[...,:3]*al+bg*(1-al)).astype(np.uint8)
Image.fromarray(vis).crop((320,125,450,205)).resize((650,400),Image.NEAREST).save('collar_fix/_work/jerkin_poly3_view.png')
src=w.copy()
edge=cv2.morphologyEx(mask, cv2.MORPH_GRADIENT, np.ones((3,3),np.uint8))>0
src[edge]=(255,0,255)
Image.fromarray(src).crop((320,125,450,205)).resize((650,400),Image.NEAREST).save('collar_fix/_work/poly3_on_src.png')

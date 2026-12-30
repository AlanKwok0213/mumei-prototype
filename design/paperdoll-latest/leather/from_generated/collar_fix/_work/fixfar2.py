import numpy as np, cv2
from PIL import Image
j=np.array(Image.open('parts/leather_jerkin_torso.png').convert('RGBA'))
w=np.array(Image.open('collar_fix/_work/src_on_jerkin.png').convert('RGB'))
wi=w.astype(int)
lum=wi.mean(2)
leather=(lum<145)&(wi[...,0]>wi[...,2]-5)&(wi.min(2)<200)
k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(3,3))
lm=cv2.morphologyEx(leather.astype(np.uint8),cv2.MORPH_CLOSE,k)>0
H,W=lm.shape
yy,xx=np.mgrid[0:H,0:W]
region=(xx>=390)&(xx<=436)&(yy>=134)&(yy<=182)
out=j.copy()
sel=region & lm
out[sel,:3]=w[sel]
out[sel,3]=255
out[region & ~lm,3]=0
# soften alpha edge
a=out[...,3].astype(np.float32)
# only blur within expanded region
Image.fromarray(out).save('collar_fix/_work/jerkin_far2.png')
bg=np.zeros((H,W,3),np.uint8); bg[:]=210
al=out[...,3:4]/255.0
vis=(out[...,:3]*al+bg*(1-al)).astype(np.uint8)
Image.fromarray(vis).crop((370,120,460,210)).resize((450,450),Image.NEAREST).save('collar_fix/_work/jerkin_far2_view.png')
print('done')

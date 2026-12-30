import numpy as np, cv2
from PIL import Image
j=np.array(Image.open('parts/leather_jerkin_torso.png').convert('RGBA'))
w=np.array(Image.open('collar_fix/_work/src_on_jerkin.png').convert('RGB'))
hsv=cv2.cvtColor(w,cv2.COLOR_RGB2HSV)
h,s,v=[hsv[...,k].astype(int) for k in range(3)]
leather=((h>=2)&(h<=28)&(s>=55)&(v<=200)) | ((v<70)&(s>=30))
bg=w.min(2)>225
leather=leather & ~bg
k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(3,3))
lm=cv2.morphologyEx(leather.astype(np.uint8), cv2.MORPH_CLOSE, k)>0
H,W=lm.shape
yy,xx=np.mgrid[0:H,0:W]
# far collar work region, avoid strap which is lower left
region=(xx>=388)&(xx<=446)&(yy>=132)&(yy<=186)
# exclude diagonal strap: strap runs from lower left. Keep region above neckline? We'll restrict to collar by connectivity from far collar seed
seed=np.zeros_like(lm)
seed[150,420]=True
# connected component of leather containing seed, limited to region expanded
num,lab=cv2.connectedComponents(lm.astype(np.uint8),8)
sid=lab[150,420]
comp=lab==sid
print('comp',comp.sum(),'seed label',sid)
use=comp & region
# also include collar pixels slightly outside if connected and y<188
out=j.copy()
# within region, set leather from source, clear non-leather
chg=region & (xx>=392)
# don't wipe strap: strap is on left lower. Identify strap by being left of neck and lower.
# Let's just apply and inspect
out[chg & lm,:3]=w[chg & lm]
out[chg & lm,3]=255
out[chg & ~lm,3]=0
Image.fromarray(out).save('collar_fix/_work/jerkin_far_try.png')
bgim=np.zeros((H,W,3),np.uint8); bgim[:]=210
al=out[...,3:4]/255
vis=(out[...,:3]*al+bgim*(1-al)).astype(np.uint8)
Image.fromarray(vis).crop((370,120,460,210)).resize((450,450),Image.NEAREST).save('collar_fix/_work/jerkin_far_try_view.png')
print('done')

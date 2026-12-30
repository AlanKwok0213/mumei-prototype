import numpy as np, cv2
from PIL import Image
pel=np.array(Image.open('parts/leather_trousers_pelvis_briefs.png').convert('RGBA'))
src=np.array(Image.open('collar_fix/_work/src_on_jerkin.png').convert('RGB'))
H,W=pel.shape[:2]
yy,xx=np.mgrid[0:H,0:W]
si=src.astype(int)
lum=si.mean(2)
# leather vs pale background
leather=(lum<150)&(si[...,0]>si[...,2]-8)
# source trouser silhouette in pelvis/crotch band
band=(yy>=300)&(yy<=425)
# limit x to trousers, exclude kicked boot on left which is lower
region=band & (xx>=325) & (xx<=455) & leather
# remove background gaps: keep pixels connected to existing pelvis
seed=(pel[...,3]>40)
mask=region | seed
# connected component containing seed
n,lab=cv2.connectedComponents(mask.astype(np.uint8))
keep=np.zeros_like(mask)
for i in range(1,n):
    comp=lab==i
    if np.any(comp & seed):
        keep |= comp
out=pel.copy()
add=keep & (pel[...,3]<20)
out[add,:3]=src[add]
out[add,3]=255
# also replace existing pelvis pixels with source where source is leather, to match seams
rep=(pel[...,3]>20)&leather
out[rep,:3]=src[rep]
Image.fromarray(out).save('collar_pants_fix/_work/pelvis_ext.png')
print('added', int(add.sum()), 'bbox', Image.fromarray(out).getbbox())
bg=np.zeros((H,W,3),np.uint8); bg[:]=200
al=out[...,3:4]/255.
vis=(out[...,:3]*al+bg*(1-al)).astype(np.uint8)
Image.fromarray(vis).crop((310,270,470,450)).resize((480,540), Image.NEAREST).save('collar_pants_fix/_work/pelvis_ext_view.png')

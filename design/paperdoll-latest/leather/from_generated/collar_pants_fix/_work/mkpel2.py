import numpy as np, cv2
from PIL import Image
pel=np.array(Image.open('parts/leather_trousers_pelvis_briefs.png').convert('RGBA'))
src=np.array(Image.open('collar_fix/_work/src_on_jerkin.png').convert('RGB'))
H,W=pel.shape[:2]
poly=np.array([
 [336,293],[350,292],[445,291],[448,310],[446,350],[442,385],
 [436,405],[420,412],[400,408],[386,400],[372,388],[360,370],
 [350,345],[344,320],[336,305]
], np.int32)
mask=np.zeros((H,W),np.uint8)
cv2.fillPoly(mask,[poly],255)
si=src.astype(int)
lum=si.mean(2)
leather=(lum<165)
out=np.zeros_like(pel)
sel=(mask>0)&leather
out[sel,:3]=src[sel]
out[sel,3]=255
# keep original top flaps if source missed them
top=(pel[...,3]>20)&(np.arange(H)[:,None]<312)
out[top]=pel[top]
Image.fromarray(out).save('collar_pants_fix/_work/pelvis_poly.png')
bg=np.zeros((H,W,3),np.uint8); bg[:]=200
al=out[...,3:4]/255.
vis=(out[...,:3]*al+bg*(1-al)).astype(np.uint8)
Image.fromarray(vis).crop((310,270,470,450)).resize((480,540), Image.NEAREST).save('collar_pants_fix/_work/pelvis_poly_view.png')
print('bbox', Image.fromarray(out).getbbox(), 'n', int(sel.sum()))

import numpy as np, cv2
from PIL import Image
j=np.array(Image.open('parts/leather_jerkin_torso.png').convert('RGBA'))
out=np.array(Image.open('collar_fix/_work/jerkin_poly3.png').convert('RGBA'))
w=np.array(Image.open('collar_fix/_work/src_on_jerkin.png').convert('RGB'))
H,W=j.shape[:2]
poly=np.array([
 [397,145],[405,147],[414,150],[423,153],[429,156],
 [432,160],[432,168],[428,173],[420,174],[412,173],
 [406,170],[403,165],[401,159],[398,152],[397,147]
], np.int32)
mask=np.zeros((H,W),np.uint8)
cv2.fillPoly(mask,[poly],255)
yy,xx=np.mgrid[0:H,0:W]
# restore original leather that was cleared but is the neckline/chest, not the old far collar defect
cleared=(j[...,3]>20)&(out[...,3]<20)&(mask==0)
# old far collar lives roughly x>=396 and y<=172, but neckline is the left connected piece.
# Restore cleared pixels whose original color is leather AND that are connected to chest below,
# excluding a thin spike. First just restore all cleared original pixels and see.
rest=out.copy()
rest[cleared]=j[cleared]
Image.fromarray(rest).save('collar_fix/_work/jerkin_poly4.png')
bg=np.zeros((H,W,3),np.uint8); bg[:]=210
al=rest[...,3:4]/255.0
vis=(rest[...,:3]*al+bg*(1-al)).astype(np.uint8)
Image.fromarray(vis).crop((320,125,450,205)).resize((650,400),Image.NEAREST).save('collar_fix/_work/jerkin_poly4_view.png')
print('cleared restored candidates', int(cleared.sum()))
for y in range(140,176):
    xs=np.where(cleared[y])[0]
    if len(xs):
        print(y, int(xs.min()), int(xs.max()), int(len(xs)))

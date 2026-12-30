import numpy as np, cv2
from PIL import Image
j=np.array(Image.open('parts/leather_jerkin_torso.png').convert('RGBA'))
w=np.array(Image.open('collar_fix/_work/src_on_jerkin.png').convert('RGB'))
H,W=j.shape[:2]
poly=np.array([
 [396,144],[404,146],[414,149],[424,153],[431,157],
 [436,162],[437,170],[434,176],[426,178],[416,177],
 [408,175],[403,172],[400,166],[398,158],[396,150]
], np.int32)
mask=np.zeros((H,W),np.uint8)
cv2.fillPoly(mask,[poly],255)
yy,xx=np.mgrid[0:H,0:W]
out=j.copy()
# remove original far-collar material that sticks outside the source collar, above the chest
zone=(xx>=386)&(xx<=438)&(yy>=136)&(yy<=174)
out[zone & (mask==0), 3]=0
sel=mask>0
out[sel,:3]=w[sel]
out[sel,3]=255
Image.fromarray(out).save('collar_fix/_work/jerkin_poly2.png')
bg=np.zeros((H,W,3),np.uint8); bg[:]=210
def view(arr, path, box=(320,125,450,205)):
    al=arr[...,3:4]/255.0
    vis=(arr[...,:3]*al+bg*(1-al)).astype(np.uint8)
    Image.fromarray(vis).crop(box).resize(((box[2]-box[0])*5,(box[3]-box[1])*5),Image.NEAREST).save(path)
view(out,'collar_fix/_work/jerkin_poly2_view.png')
src=np.array(Image.open('collar_fix/_work/src_on_jerkin.png').convert('RGB'))
edge=cv2.morphologyEx(mask, cv2.MORPH_GRADIENT, np.ones((3,3),np.uint8))>0
src[edge]=(255,0,255)
Image.fromarray(src).crop((320,125,450,205)).resize((650,400),Image.NEAREST).save('collar_fix/_work/poly2_on_src.png')
print('ok')

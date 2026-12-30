import numpy as np, cv2
from PIL import Image
j=np.array(Image.open('parts/leather_jerkin_torso.png').convert('RGBA'))
w=np.array(Image.open('collar_fix/_work/src_on_jerkin.png').convert('RGB'))
H,W=j.shape[:2]
# far collar polygon traced on source grid, jerkin coordinates
poly=np.array([
 [396,144],[404,146],[414,149],[424,153],[431,157],
 [435,162],[434,170],[428,174],[418,173],[410,171],
 [405,168],[402,162],[400,156],[397,150],[396,146]
], np.int32)
mask=np.zeros((H,W),np.uint8)
cv2.fillPoly(mask,[poly],255)
# region to clear: old far collar including spike, but not chest below fold
yy,xx=np.mgrid[0:H,0:W]
clear=(xx>=388)&(xx<=436)&(yy>=136)&(yy<=176)
# do not clear pixels that are part of the chest below the collar fold and outside polygon? 
# clear only where old jerkin is collar-like OR inside polygon
out=j.copy()
out[clear,3]=0
# restore chest that was cleared below collar: chest is below inner fold.
# We'll restore original jerkin where clear and below a lower boundary and outside polygon, if original was opaque and not the notch.
# Simpler: restore original where y>=172 and x<=436, except if inside polygon we use source.
restore = clear & (yy>=172)
out[restore]=j[restore]
sel=mask>0
out[sel,:3]=w[sel]
out[sel,3]=255
Image.fromarray(out).save('collar_fix/_work/jerkin_poly.png')
bg=np.zeros((H,W,3),np.uint8); bg[:]=210
def view(arr, path):
    al=arr[...,3:4]/255.0
    vis=(arr[...,:3]*al+bg*(1-al)).astype(np.uint8)
    Image.fromarray(vis).crop((320,125,450,200)).resize((650,375),Image.NEAREST).save(path)
view(out,'collar_fix/_work/jerkin_poly_view.png')
# overlay polygon on source
src=Image.open('collar_fix/_work/src_on_jerkin.png').convert('RGB')
ov=np.array(src)
edge=cv2.morphologyEx(mask, cv2.MORPH_GRADIENT, np.ones((3,3),np.uint8))>0
ov[edge]=(255,0,255)
Image.fromarray(ov).crop((320,125,450,200)).resize((650,375),Image.NEAREST).save('collar_fix/_work/poly_on_src.png')
print('poly', int(sel.sum()))

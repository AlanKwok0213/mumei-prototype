import cv2, numpy as np
from scipy import ndimage as ndi
img=cv2.imread('v7_bg_gen1.jpg'); H,W=img.shape[:2]
raw=cv2.imread('v9_knight_mask_raw.png',0)>127
f=img.astype(int); B,G,R=f[...,0],f[...,1],f[...,2]
L=cv2.cvtColor(img,cv2.COLOR_BGR2GRAY).astype(float)
yy,xx=np.mgrid[0:H,0:W]
m=raw.copy()
# 1 mountains left: keep only reddish cape pixels
mtn_zone=(xx<235)&(yy>380)&(yy<515)
is_cape=(R-G>=12)&(L<100)
m[mtn_zone & ~is_cape]=False
# 2 cape holes
cape_region=np.zeros((H,W),np.uint8)
poly=np.array([(0,250),(60,225),(140,215),(200,200),(250,190),(262,260),(250,330),(235,400),(215,470),(190,525),(120,530),(60,520),(0,500)],np.int32)
cv2.fillPoly(cape_region,[poly],1)
m[(cape_region>0)&(L>112)]=False
# left distant band above foreground cliff top
band=np.zeros((H,W),np.uint8)
bp=np.array([(0,470),(235,470),(235,505),(200,512),(160,522),(120,530),(80,536),(40,540),(0,543)],np.int32)
cv2.fillPoly(band,[bp],1)
m[(band>0)&~((R-G>=12)&(L<100))]=False
# 3 between legs: polygon gap
gap=np.zeros((H,W),np.uint8)
gp=np.array([(272,440),(300,440),(318,450),(345,455),(352,470),(356,500),(358,524),(270,524),(270,500)],np.int32)
cv2.fillPoly(gap,[gp],1)
m[(gap>0)&(L>95)]=False
# also light tatters? keep dark
lab,n=ndi.label(m)
sizes=ndi.sum(m,lab,range(1,n+1)); m=lab==(np.argmax(sizes)+1)
# remove small isolated bg specks inside? 
np.save('v9_mask.npy',m)
cv2.imwrite('v9_knight_mask.png',(m*255).astype(np.uint8))
v=np.where(m[...,None],img,np.array([255,0,255],np.uint8)).astype(np.uint8)
cv2.imwrite('/tmp/m4.png',cv2.resize(v[:,:640],None,fx=1.6,fy=1.6,interpolation=cv2.INTER_NEAREST))

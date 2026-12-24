import cv2, numpy as np
from scipy import ndimage as ndi
img=cv2.imread('v7_bg_gen1.jpg'); H,W=img.shape[:2]
raw=cv2.imread('v9_knight_mask_raw.png',0)>127
L=cv2.cvtColor(img,cv2.COLOR_BGR2GRAY).astype(float)
yy,xx=np.mgrid[0:H,0:W]
# 1) remove distant mountains left of cape (above cliff top ~ y505..520)
mtn_zone = (xx<230) & (yy>385) & (yy<525)
cape_dark = L<85
# close small gaps in cape_dark
cd = ndi.binary_closing(cape_dark, iterations=2)
m = raw.copy()
m[mtn_zone & ~cd] = False
# also anything left of x and light
# 2) cape holes: light pixels inside cape region
cape_region = np.zeros((H,W),np.uint8)
poly=np.array([(0,250),(60,225),(140,215),(200,200),(250,190),(262,260),(250,330),(235,400),(215,470),(190,525),(120,530),(60,520),(0,500)],np.int32)
cv2.fillPoly(cape_region,[poly],1)
holes = (cape_region>0) & (L>112)
holes = ndi.binary_opening(holes, iterations=1)
m[holes]=False
# 3) keep largest component
lab,n=ndi.label(m)
if n>1:
    sizes=ndi.sum(m,lab,range(1,n+1)); m = lab==(np.argmax(sizes)+1)
# fill tiny holes inside knight (not cape) : skip
np.save('v9_mask.npy', m)
cv2.imwrite('v9_knight_mask.png', (m*255).astype(np.uint8))
a=m[...,None]
v=np.where(a,img,np.array([255,0,255],np.uint8)).astype(np.uint8)
cv2.imwrite('/tmp/m2.png', cv2.resize(v[:,:640],None,fx=1.6,fy=1.6,interpolation=cv2.INTER_NEAREST))

import numpy as np, cv2
from PIL import Image, ImageDraw
j=np.array(Image.open('parts/leather_jerkin_torso.png').convert('RGBA'))
a=j[...,3]>40
# near collar: left flap above y~172 and x<380
H,W=a.shape
yy,xx=np.mgrid[0:H,0:W]
col=a & (xx<382) & (yy<176)
print('collar px',col.sum())
vis=np.zeros((H,W,3),np.uint8); vis[:]=220
vis[a]=(110,70,40)
vis[col]=(220,40,40)
Image.fromarray(vis).crop((310,120,460,230)).resize((450,330),Image.NEAREST).save('collar_fix/_work/collar_mask.png')
# also print row extents
for y in range(130,180,2):
    xs=np.where(col[y])[0]
    if len(xs): print(y, xs.min(), xs.max(), len(xs))

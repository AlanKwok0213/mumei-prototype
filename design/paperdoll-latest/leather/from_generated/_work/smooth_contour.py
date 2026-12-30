
import numpy as np, cv2
from PIL import Image
PARTS='/workspace/paperdoll_1228/leather_parts_1230/from_generated/parts/'
A=np.array(Image.open(PARTS+'leather_trousers_shin_imgL.png').convert('RGBA'))
m=(A[:,:,3]>40).astype(np.uint8)
# close small notches then open spikes, then blur
k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5))
c=cv2.morphologyEx(m, cv2.MORPH_CLOSE, k)
c=cv2.morphologyEx(c, cv2.MORPH_OPEN, k)
soft=cv2.GaussianBlur(c*255, (0,0), 1.0)
S=A.copy()
S[:,:,3]=np.minimum(A[:,:,3], soft)
S[:,:,3][S[:,:,3]<18]=0
crop=S[480:690,280:385]
bg=np.zeros(crop.shape[:2]+(3,),np.uint8); bg[:]=(255,0,255)
al=crop[:,:,3:4]/255.0
out=(crop[:,:,:3]*al+bg*(1-al)).astype(np.uint8)
Image.fromarray(out).resize((out.shape[1]*3,out.shape[0]*3), Image.NEAREST).save('/workspace/paperdoll_1228/leather_parts_1230/from_generated/_work/smooth_morph.png')
print('changed', int(((A[:,:,3]>18)!=(S[:,:,3]>18)).sum()))


import numpy as np, cv2
from PIL import Image
PARTS='/workspace/paperdoll_1228/leather_parts_1230/from_generated/parts/'
A=np.array(Image.open(PARTS+'leather_trousers_shin_imgL.png').convert('RGBA'))
a=A[:,:,3]
for sig in (0.8, 1.2, 1.8):
    b=cv2.GaussianBlur(a, (0,0), sig)
    # keep interior opaque
    S=A.copy(); S[:,:,3]=b
    S[:,:,3][b<18]=0
    crop=S[480:690,280:385]
    bg=np.zeros(crop.shape[:2]+(3,),np.uint8); bg[:]=(255,0,255)
    al=crop[:,:,3:4]/255.0
    out=(crop[:,:,:3]*al+bg*(1-al)).astype(np.uint8)
    Image.fromarray(out).resize((out.shape[1]*3,out.shape[0]*3), Image.NEAREST).save(f'/workspace/paperdoll_1228/leather_parts_1230/from_generated/_work/smooth_{sig}.png')
print('ok')

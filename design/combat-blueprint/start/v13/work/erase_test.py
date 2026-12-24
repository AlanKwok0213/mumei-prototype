
import numpy as np, cv2
from PIL import Image
def placed(cut, s, x, y, shape):
    W=int(round(cut.shape[1]*s)); H=int(round(cut.shape[0]*s))
    t=cv2.resize(cut,(W,H),interpolation=cv2.INTER_AREA)
    A=np.zeros(shape[:2],np.float32); RGB=np.zeros(shape,np.float32)
    A[y:y+H,x:x+W]=t[...,3]/255.0
    RGB[y:y+H,x:x+W]=t[...,:3]
    return A,RGB
# appearance
P=np.asarray(Image.open('../../v12/05_appearance_v12.png').convert('RGB')).astype(np.float32)
old=np.asarray(Image.open('../../v12/chars/char_uo_japanese.png').convert('RGBA'))
A,RGB=placed(old,0.581,344,216,P.shape)
m=(A>0.02).astype(np.uint8)
m=cv2.dilate(m,np.ones((5,5),np.uint8))
# protect name plate: rows above ? find plate bottom
bg=cv2.inpaint(P.astype(np.uint8),m*255,7,cv2.INPAINT_TELEA).astype(np.float32)
Image.fromarray(bg.astype(np.uint8)).crop((200,180,800,900)).save('erase_app.png')
# identity
Q=np.asarray(Image.open('../../v12/04_identity_v12.png').convert('RGB')).astype(np.float32)
A2,RGB2=placed(old,0.36,1476,296,Q.shape)
m2=cv2.dilate((A2>0.02).astype(np.uint8),np.ones((5,5),np.uint8))
bg2=cv2.inpaint(Q.astype(np.uint8),m2*255,7,cv2.INPAINT_TELEA)
Image.fromarray(bg2).crop((1380,260,1800,760)).save('erase_sum.png')

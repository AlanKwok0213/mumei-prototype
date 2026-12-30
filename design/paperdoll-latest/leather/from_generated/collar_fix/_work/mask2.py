import numpy as np, cv2
from PIL import Image
w=np.array(Image.open('collar_fix/_work/src_on_jerkin.png').convert('RGB')).astype(int)
lum=w.mean(2)
leather=(lum<145)&(w[...,0]>w[...,2]-5)&(w.min(2)<200)
k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(3,3))
lm=cv2.morphologyEx(leather.astype(np.uint8),cv2.MORPH_CLOSE,k)
# fill small holes
Image.fromarray(lm*255).crop((320,120,460,220)).resize((560,400),Image.NEAREST).save('collar_fix/_work/srcmask2.png')
print('done')

import numpy as np
from PIL import Image
j=np.array(Image.open('parts/leather_jerkin_torso.png').convert('RGBA'))
w=np.array(Image.open('collar_fix/_work/src_on_jerkin.png').convert('RGB'))
# alpha visualization
al=np.stack([j[...,3]]*3,-1)
Image.fromarray(al).crop((340,125,450,200)).resize((440,300),Image.NEAREST).save('collar_fix/_work/neck_alpha.png')
# source leather mask in jerkin space
import cv2
src=np.array(Image.open('_work/source.jpg').convert('RGB'))
hsv=cv2.cvtColor(src,cv2.COLOR_RGB2HSV)
h,s,v=hsv[...,0].astype(int),hsv[...,1].astype(int),hsv[...,2].astype(int)
leather=((h>=3)&(h<=30)&(s>=60)&(v<=235)&(v>=12)).astype(np.uint8)*255
M=np.load('collar_fix/_work/src_to_jerkin.npy')
lw=cv2.warpAffine(leather,M,(768,768),flags=cv2.INTER_LINEAR)
Image.fromarray(lw).crop((310,120,460,230)).resize((450,330),Image.NEAREST).save('collar_fix/_work/src_leather_mask.png')

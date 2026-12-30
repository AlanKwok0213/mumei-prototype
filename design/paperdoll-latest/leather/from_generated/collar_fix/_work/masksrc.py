import numpy as np, cv2
from PIL import Image
w=np.array(Image.open('collar_fix/_work/src_on_jerkin.png').convert('RGB'))
hsv=cv2.cvtColor(w,cv2.COLOR_RGB2HSV)
h,s,v=[hsv[...,k].astype(int) for k in range(3)]
# leather brown: hue around 5-25, sat moderate, not pale skin
leather=(h>=2)&(h<=28)&(s>=55)&(v<=200)
# also dark leather
dark=(v<70)&(s>=30)
leather=leather|dark
# background is light gray ~242
bg=(w.min(2)>225)
leather=leather & ~bg
k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(3,3))
lm=cv2.morphologyEx(leather.astype(np.uint8), cv2.MORPH_CLOSE, k)
Image.fromarray(lm*255).crop((370,120,460,210)).resize((450,450),Image.NEAREST).save('collar_fix/_work/srcmask_far.png')
# print some pixel samples
for y,x in [(145,400),(150,410),(155,405),(160,400),(148,395),(170,410),(165,395),(140,420)]:
    print(y,x,w[y,x],hsv[y,x], 'L' if lm[y,x] else '-')
print('done')

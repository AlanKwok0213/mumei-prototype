import numpy as np, cv2
from PIL import Image
w=np.array(Image.open('collar_fix/_work/src_on_jerkin.png').convert('RGB'))
hsv=cv2.cvtColor(w,cv2.COLOR_RGB2HSV)
# scan a column
for x in range(390,445,4):
    row=[]
    for y in range(135,185,4):
        row.append(f'{y}:{tuple(int(v) for v in w[y,x])}')
    print('x',x,' '.join(row))


import numpy as np
from PIL import Image
P=np.asarray(Image.open('../../v12/05_appearance_v12.png').convert('RGB')).astype(int)
for Y in range(196,270,4):
    print(Y, [tuple(P[Y,x]) for x in range(340,640,30)])

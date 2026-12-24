
import numpy as np
from PIL import Image
P=np.asarray(Image.open('../../v12/05_appearance_v12.png').convert('RGB')).astype(int)
print('row236', [(x,tuple(P[236,x])) for x in range(300,700,4)])
print('col480', [(y,tuple(P[y,480])) for y in range(205,266)])

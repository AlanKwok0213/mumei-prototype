
import os
os.chdir('/workspace/paperdoll_1228/leather_parts_1230/from_generated')
from PIL import Image, ImageDraw
import numpy as np
# find collar bbox per frame by dark pixels in upper body
for i in (0,4,8,12):
    im=np.array(Image.open(f'collar_pants_fix/_work/v5f_{i:02d}.png').convert('RGB'))
    dark=(im.mean(2)<90)
    dark[230:]=False
    ys,xs=np.where(dark)
    print(i, xs.min(), ys.min(), xs.max(), ys.max())

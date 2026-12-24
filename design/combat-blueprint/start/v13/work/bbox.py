
import numpy as np
from PIL import Image
import glob
for f in sorted(glob.glob('../../v12/chars/*.png')):
    im=np.asarray(Image.open(f).convert('RGBA')); a=im[...,3]
    ys,xs=np.where(a>10)
    print(f, im.shape, 'bbox', xs.min(),xs.max(),ys.min(),ys.max())

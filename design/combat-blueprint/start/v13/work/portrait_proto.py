
import numpy as np, cv2
from PIL import Image
cuts={k:np.asarray(Image.open(f).convert('RGBA')) for k,f in [('jp','jp_ab2_cut.png'),('eu','eu_ab1_cut.png'),('cn','cn_ab2_cut.png')]}
def head_box(c):
    a=c[...,3]>128
    ys,xs=np.where(a)
    top=ys.min()
    # hood width measured in band 4%-14% of figure height
    H=ys.max()-top
    band=a[int(top+0.04*H):int(top+0.14*H)]
    cols=np.where(band.any(0))[0]
    return top, cols.min(), cols.max()
for k,c in cuts.items():
    print(k, head_box(c), c.shape)

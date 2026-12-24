
import numpy as np
from PIL import Image
def info(f):
    im=np.asarray(Image.open(f).convert('RGBA')); a=im[...,3]/255.0
    H=im.shape[0]
    # body center: use rows in torso band 35%-60% height, ignore thin weapon by using median of column mass? 
    ys,xs=np.where(a>0.5)
    band=(ys>0.35*H)&(ys<0.6*H)
    # feet band bottom 6%
    fb=ys>0.94*H
    print(f.split('/')[-1], 'bbox', xs.min(), xs.max(), ys.min(), ys.max(),
          'torso x median', np.median(xs[band]).round(1), 'feet x median', np.median(xs[fb]).round(1), 'feet x range', xs[fb].min(), xs[fb].max())
for f in ['../../v12/chars/char_uo_japanese.png','../../v12/chars/char_uo_european.png','../../v12/chars/char_uo_chinese.png','jp_ab2_cut.png','eu_ab1_cut.png','cn_ab2_cut.png']:
    info(f)

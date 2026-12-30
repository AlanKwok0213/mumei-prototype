
import numpy as np
from PIL import Image, ImageDraw
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB')).astype(int)
v5=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_collar_v5.png').convert('RGBA'))
trial=np.array(Image.open(base+'collar_fix/parts/leather_jerkin_torso_collar.png').convert('RGBA'))

print('v5 near columns vertical span x=318..340')
for x in range(318,342):
    ys=np.where(v5[:,x,3]>20)[0]
    ys=ys[(ys>=130)&(ys<=175)]
    ts=np.where(trial[:,x,3]>20)[0]
    ts=ts[(ts>=130)&(ts<=175)]
    print(f'x{x} v5 { (int(ys.min()), int(ys.max()), len(ys)) if len(ys) else None } trial {(int(ts.min()), int(ts.max()), len(ts)) if len(ts) else None}')

# source: classify leather vs skin in near collar
print('\nsource near collar columns')
for x in range(318,342):
    ys=[]
    for y in range(132,172):
        r,g,b=src[y,x]
        lum=(r+g+b)/3.0
        bg = min(r,g,b)>210 and max(r,g,b)-min(r,g,b)<25
        skin = (r>165 and r-b>35 and g>120 and lum>145)
        leather = (not bg) and (not skin) and lum<165 and r+8>=b
        if leather:
            ys.append(y)
    print(f'x{x} leather ys {ys}')

# save big crops
def crop_save(arr, box, path, scale=10):
    x0,y0,x1,y1=box
    Image.fromarray(arr).crop((x0,y0,x1,y1)).resize(((x1-x0)*scale,(y1-y0)*scale), Image.NEAREST).save(path)

crop_save(src.astype(np.uint8), (314,140,350,168), base+'collar_pants_fix/_work/view/src_tip_big.png')
bg=np.full(src.shape, 235, np.uint8)
a=v5[...,3:4]/255.0
comp=(v5[...,:3]*a + bg*(1-a)).astype(np.uint8)
crop_save(comp, (314,140,350,168), base+'collar_pants_fix/_work/view/v5_tip_big.png')
crop_save(src.astype(np.uint8), (390,138,445,175), base+'collar_pants_fix/_work/view/src_far_big.png')
crop_save(comp, (390,138,445,175), base+'collar_pants_fix/_work/view/v5_far_big.png')
print('crops saved')

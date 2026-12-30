
import numpy as np
from PIL import Image, ImageDraw
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/parts/'
thL=np.array(Image.open(base+'leather_trousers_thigh_imgL.png').convert('RGBA'))
thR=np.array(Image.open(base+'leather_trousers_thigh_imgR.png').convert('RGBA'))
shL=np.array(Image.open(base+'leather_trousers_shin_imgL.png').convert('RGBA'))
shR=np.array(Image.open(base+'leather_trousers_shin_imgR.png').convert('RGBA'))

def prof(name,a,y0,y1):
    m=a[...,3]>20
    print(name)
    for y in range(y0,y1):
        xs=np.where(m[y])[0]
        if len(xs)==0:
            print(f'  y{y} empty')
        else:
            # gaps inside span
            span=m[y, xs.min():xs.max()+1]
            gaps=int((~span).sum())
            print(f'  y{y} x {xs.min()}-{xs.max()} n {len(xs)} gaps {gaps}')

prof('thL', thL, 490, 525)
prof('shL', shL, 480, 530)
prof('thR', thR, 490, 522)
prof('shR', shR, 465, 520)

# composite rest near: shin then thigh
def comp(layers):
    bg=Image.new('RGBA',(768,768),(242,242,242,255))
    for a in layers:
        bg.alpha_composite(Image.fromarray(a))
    return bg.convert('RGB')

near=comp([shL, thL])
far=comp([thR, shR])
near.crop((290,460,390,560)).resize((400,400), Image.NEAREST).save('/workspace/paperdoll_1228/leather_parts_1230/from_generated/collar_pants_fix/_work/view/rest_near_knee.png')
far.crop((380,450,480,550)).resize((400,400), Image.NEAREST).save('/workspace/paperdoll_1228/leather_parts_1230/from_generated/collar_pants_fix/_work/view/rest_far_knee.png')
print('saved')

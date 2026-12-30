
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB')).astype(int)
f=np.array(Image.open(base+'collar_pants_fix/_work/v6f_00.png').convert('RGB')).astype(int)
# source outline pixels: darker than skin, left of collar outer, y154-175, x312-336
lum=src.mean(2)
yy,xx=np.mgrid[0:768,0:768]
outline=(yy>=153)&(yy<=176)&(xx>=310)&(xx<=336)&(lum<190)&(lum>90)
out=f.copy()
out[outline]=(220,30,30)
Image.fromarray(out[130:200,300:390].astype(np.uint8)).resize((540,420), Image.NEAREST).save(base+'collar_pants_fix/_work/view/ovcurve.png')
# also show source with same outline marked
s2=src.copy()
s2[outline]=(220,30,30)
Image.fromarray(s2[130:200,300:390].astype(np.uint8)).resize((540,420), Image.NEAREST).save(base+'collar_pants_fix/_work/view/ovcurve_src.png')
print(int(outline.sum()))

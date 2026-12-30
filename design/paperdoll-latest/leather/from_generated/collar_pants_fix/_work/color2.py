
import os, sys
os.chdir('/workspace/paperdoll_1228/leather_parts_1230/from_generated')
sys.path.insert(0,'_work')
import assemble as A
from PIL import Image, ImageDraw
import numpy as np

ORDER_NEW = [
    "uaR","faR","lbrR","haR",
    "briefs","lpel",
    "thR","lthR",
    "shR","lshR",
    "foR","lfoR",
    "torso","ljer",
    "neck","head",
    "shL","lshL",
    "foL","lfoL",
    "thL","lthL",
    "uaL","faL","lbrL","haL",
]
P,L=A.load()
L=dict(L)
colors={
 'lthR':(220,60,60),
 'lshR':(60,180,60),
 'lfoR':(60,60,220),
 'lpel':(220,180,40),
 'lthL':(220,60,200),
 'lshL':(40,200,220),
 'lfoL':(120,80,40),
 'briefs':(10,10,10),
}
for k,c in colors.items():
    src = L[k] if k in L else P[k]
    a=np.array(src.convert('RGBA'))
    a[...,0]=c[0]; a[...,1]=c[1]; a[...,2]=c[2]
    if k in L:
        L[k]=Image.fromarray(a)
    else:
        P[k]=Image.fromarray(a)

sheet=Image.new('RGB',(4*280, 420),(255,255,255))
for k,i in enumerate((0,4,8,12)):
    body=dict(A.rig.posed(P,i))
    le=A.posed_leather(P,L,i)
    layers=[(n, le[n] if n in le else body[n]) for n in ORDER_NEW]
    im,c=A.rig.layers.composite(layers,bg=(242,242,242,255))
    crop=im.convert('RGB').crop((230,300,560,760)).resize((270,376), Image.NEAREST)
    sheet.paste(crop,(k*280,20))
    ImageDraw.Draw(sheet).text((k*280+4,2), f'f{i}', fill=(0,0,0))
sheet.save('collar_pants_fix/_work/view/color_new.png')
print('ok')

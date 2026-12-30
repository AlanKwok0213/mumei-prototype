
import os, sys
os.chdir('/workspace/paperdoll_1228/leather_parts_1230/from_generated')
sys.path.insert(0,'_work')
import assemble as A
from PIL import Image, ImageDraw
import numpy as np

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
 'ljer':(80,80,80),
}
for k,c in colors.items():
    a=np.array(L[k].convert('RGBA'))
    a[...,0]=c[0]; a[...,1]=c[1]; a[...,2]=c[2]
    L[k]=Image.fromarray(a)

sheet=Image.new('RGB',(4*260, 520),(255,255,255))
for k,i in enumerate((0,4,8,12)):
    body=dict(A.rig.posed(P,i))
    le=A.posed_leather(P,L,i)
    layers=[(n, le[n] if n in le else body[n]) for n in A.ORDER]
    im,c=A.rig.layers.composite(layers,bg=(242,242,242,255))
    crop=im.convert('RGB').crop((250,280,540,760)).resize((250,414), Image.NEAREST)
    sheet.paste(crop,(k*260,20))
    ImageDraw.Draw(sheet).text((k*260+4,2), f'f{i}', fill=(0,0,0))
sheet.save('collar_pants_fix/_work/view/color_legs.png')
print('ok')

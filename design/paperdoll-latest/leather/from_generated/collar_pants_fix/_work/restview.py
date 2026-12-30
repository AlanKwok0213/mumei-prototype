
import os
os.chdir('/workspace/paperdoll_1228/leather_parts_1230/from_generated')
from PIL import Image, ImageDraw
import numpy as np

def flat(p, bg=(220,220,220)):
    im=Image.open(p).convert('RGBA')
    b=Image.new('RGBA',im.size,bg+(255,))
    b.alpha_composite(im)
    return b.convert('RGB')

names=[
 'parts/leather_trousers_pelvis_briefs.png',
 'parts/leather_trousers_thigh_imgL.png',
 'parts/leather_trousers_thigh_imgR.png',
 'parts/leather_trousers_shin_imgL.png',
 'parts/leather_trousers_shin_imgR.png',
 'parts/leather_boot_foot_imgL.png',
 'parts/leather_boot_foot_imgR.png',
]
sheet=Image.new('RGB',(180*len(names), 520),(240,240,240))
d=ImageDraw.Draw(sheet)
for k,n in enumerate(names):
    im=Image.open(n).convert('RGBA')
    a=np.array(im)
    ys,xs=np.where(a[...,3]>10)
    print(n, xs.min(), ys.min(), xs.max(), ys.max(), 'opaque', len(xs))
    c=flat(n).crop((280,270,480,770)).resize((170,425), Image.NEAREST)
    sheet.paste(c,(k*180,30))
    d.text((k*180+2,4), n.split('/')[-1].replace('leather_','').replace('.png',''), fill=(0,0,0))
sheet.save('collar_pants_fix/_work/view/pants_parts.png')

# rest composite of official leather if exists

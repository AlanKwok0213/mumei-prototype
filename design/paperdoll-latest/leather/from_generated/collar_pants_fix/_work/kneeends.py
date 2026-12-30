
import os
os.chdir('/workspace/paperdoll_1228/leather_parts_1230/from_generated')
from PIL import Image, ImageDraw
import numpy as np

def flat(p):
    im=Image.open(p).convert('RGBA')
    b=Image.new('RGBA',im.size,(215,215,215,255)); b.alpha_composite(im); return b.convert('RGB')

items=[
 ('thL','parts/leather_trousers_thigh_imgL.png',(300,450,420,540)),
 ('thR','parts/leather_trousers_thigh_imgR.png',(370,450,480,540)),
 ('shL','parts/leather_trousers_shin_imgL.png',(290,460,390,560)),
 ('shR','parts/leather_trousers_shin_imgR.png',(380,450,470,560)),
]
sheet=Image.new('RGB',(4*280, 320),(255,255,255))
d=ImageDraw.Draw(sheet)
for k,(n,p,box) in enumerate(items):
    c=flat(p).crop(box).resize(((box[2]-box[0])*3,(box[3]-box[1])*3), Image.NEAREST)
    sheet.paste(c,(k*280,20))
    d.text((k*280+4,2), n, fill=(0,0,0))
    a=np.array(Image.open(p).convert('RGBA'))
    ys,xs=np.where(a[...,3]>20)
    print(n, 'bbox', xs.min(), ys.min(), xs.max(), ys.max())
sheet.save('collar_pants_fix/_work/view/knee_ends.png')

# body parts
B='/workspace/paperdoll_1228/self_rig_inplace_run/v23/parts/'
import os
print(os.listdir(B))

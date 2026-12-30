
import numpy as np
from PIL import Image, ImageDraw
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
names={
 'thL':'parts/leather_trousers_thigh_imgL.png',
 'thR':'parts/leather_trousers_thigh_imgR.png',
 'shL':'parts/leather_trousers_shin_imgL.png',
 'shR':'parts/leather_trousers_shin_imgR.png',
}
crops={
 'thL':(300,470,410,540),
 'thR':(380,470,480,540),
 'shL':(290,470,390,560),
 'shR':(385,455,475,545),
}
sheet=Image.new('RGB',(4*240, 280),(230,230,230))
d=ImageDraw.Draw(sheet)
for k,(n,fn) in enumerate(names.items()):
    im=Image.open(base+fn).convert('RGBA')
    bg=Image.new('RGBA', im.size, (230,230,230,255))
    bg.alpha_composite(im)
    c=bg.convert('RGB').crop(crops[n]).resize((220,200), Image.NEAREST)
    sheet.paste(c,(k*240+10,30))
    d.text((k*240+10,8), n, fill=(0,0,0))
    a=np.array(im)
    print(n, im.size, 'alpha>0', int((a[...,3]>0).sum()), 'partial', int(((a[...,3]>0)&(a[...,3]<250)).sum()))
sheet.save(base+'collar_pants_fix/_work/view/part_knees.png')

# also body parts knees
body='/workspace/paperdoll_1228/self_rig_inplace_run/v23/parts/'
import os
print('body', os.listdir(body))

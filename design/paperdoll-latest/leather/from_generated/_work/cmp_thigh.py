
from PIL import Image
import numpy as np
for folder in ['pass3_parts','parts']:
    l=Image.open(f'/workspace/paperdoll_1228/leather_parts_1230/from_generated/{folder}/leather_trousers_thigh_imgL.png').convert('RGBA')
    bg=Image.new('RGBA', l.size, (255,0,255,255)); bg.alpha_composite(l)
    bb=l.getbbox()
    c=bg.crop((bb[0]-6,bb[1]-6,bb[2]+6,bb[3]+6)).convert('RGB')
    c=c.resize((c.size[0]*3,c.size[1]*3), Image.Resampling.NEAREST)
    c.save(f'/workspace/paperdoll_1228/leather_parts_1230/from_generated/_work/cmp_{folder}_thL.png')
    a=np.array(l)
    print(folder, 'alpha unique sample', np.unique(a[:,:,3])[:12], '...', 'semi', int(((a[:,:,3]>0)&(a[:,:,3]<250)).sum()))

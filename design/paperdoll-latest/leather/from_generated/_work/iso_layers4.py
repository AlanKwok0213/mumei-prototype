
import sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, '/workspace/paperdoll_1228/leather_parts_1230/from_generated/_work')
import assemble as A
P, L = A.load()
i=4
body = dict(A.rig.posed(P, i))
leath = A.posed_leather(P, L, i)
names=['thR','lthR','shR','lshR','thL','lthL','shL','lshL','briefs','lpel']
tiles=[]
for n in names:
    im = leath[n] if n in leath else body[n]
    im=im.convert('RGBA')
    bg=Image.new('RGBA', im.size, (255,0,255,255))
    bg.alpha_composite(im)
    crop=bg.crop((120,280,700,760)).convert('RGB')
    d=ImageDraw.Draw(crop)
    d.text((4,4), n, fill=(0,0,0))
    tiles.append(crop)
w,h=tiles[0].size
sheet=Image.new('RGB',(w*5,h*2))
for k,t in enumerate(tiles):
    sheet.paste(t,((k%5)*w,(k//5)*h))
sheet.save('/workspace/paperdoll_1228/leather_parts_1230/from_generated/_work/iso_layers4.png')
print('ok', w, h)

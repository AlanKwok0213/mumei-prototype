
import sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, '/workspace/paperdoll_1228/leather_parts_1230/from_generated/_work')
import assemble as A
P, L = A.load()
i=0
body = dict(A.rig.posed(P, i))
leath = A.posed_leather(P, L, i)
names=['shR','lshR','shL','lshL','thR','lthR','thL','lthL','foL','lfoL','foR','lfoR']
tiles=[]
for n in names:
    im = (leath[n] if n in leath else body[n]).convert('RGBA')
    bg=Image.new('RGBA', im.size, (255,0,255,255))
    bg.alpha_composite(im)
    crop=bg.crop((240,420,500,720)).convert('RGB')
    d=ImageDraw.Draw(crop)
    d.text((4,4), n, fill=(255,255,255))
    tiles.append(crop)
w,h=tiles[0].size
sheet=Image.new('RGB',(w*4,h*3))
for k,t in enumerate(tiles):
    sheet.paste(t,((k%4)*w,(k//4)*h))
sheet.save('/workspace/paperdoll_1228/leather_parts_1230/from_generated/_work/iso_knee0.png')
print('ok')

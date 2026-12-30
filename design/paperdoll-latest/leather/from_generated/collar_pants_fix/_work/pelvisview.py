import numpy as np
from PIL import Image, ImageDraw
osdir='collar_pants_fix/_work'
import os
os.makedirs(osdir, exist_ok=True)
def flat(path, bg=(200,200,200,255)):
    im=Image.open(path).convert('RGBA')
    b=Image.new('RGBA', im.size, bg)
    b.alpha_composite(im)
    return b.convert('RGB')
# source aligned
src=Image.open('collar_fix/_work/src_on_jerkin.png').convert('RGB')
src.crop((300,250,480,430)).resize((540,540), Image.NEAREST).save(osdir+'/src_pelvis.png')
flat('parts/leather_trousers_pelvis_briefs.png').crop((310,270,470,400)).resize((480,390), Image.NEAREST).save(osdir+'/pelvis_part.png')
# assembled pelvis crops
tiles=[]
for i in (0,4,8,12):
    im=Image.open(f'frames/frame_{i:02d}.png').convert('RGB')
    tiles.append(im.crop((320,270,480,430)).resize((320,320), Image.LANCZOS))
out=Image.new('RGB',(320*4,320))
for k,t in enumerate(tiles): out.paste(t,(k*320,0))
out.save(osdir+'/assembled_pelvis.png')
print('ok')

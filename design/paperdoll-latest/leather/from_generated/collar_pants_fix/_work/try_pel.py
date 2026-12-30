import sys, os
sys.path.insert(0,'_work')
import assemble as A
import numpy as np
from PIL import Image, ImageDraw

P,L=A.load()
L=dict(L)
L['ljer']=Image.open('collar_fix/parts/leather_jerkin_torso_collar.png').convert('RGBA')
L['lpel']=Image.open('collar_pants_fix/_work/pelvis_poly.png').convert('RGBA')
col=Image.open('collar_fix/parts/leather_jerkin_collar_over.png').convert('RGBA')

def render(i):
    body=dict(A.rig.posed(P,i))
    le=A.posed_leather(P,L,i)
    Q=dict(P); Q['torso']=col
    le['lcol']=dict(A.rig.posed(Q,i))['torso']
    layers=[]
    for n in list(A.ORDER)+['lcol']:
        layers.append((n, le[n] if n in le else body[n]))
    im,c=A.rig.layers.composite(layers,bg=(242,242,242,255))
    return im.convert('RGB')

tiles=[]
for i in (0,4,8,12):
    im=render(i)
    im.save(f'collar_pants_fix/_work/trypel_{i:02d}.png')
    tiles.append(im.crop((300,250,500,560)).resize((300,465), Image.LANCZOS))
out=Image.new('RGB',(300*4,465))
for k,t in enumerate(tiles): out.paste(t,(k*300,0))
out.save('collar_pants_fix/_work/trypel_sheet.png')
print('done')

import sys
sys.path.insert(0,'_work')
import assemble as A
from PIL import Image
import numpy as np

P,L=A.load()
L=dict(L)

def tint(im, color):
    a=np.array(im.convert('RGBA'))
    m=a[...,3]>20
    for c in range(3):
        a[...,c][m]=(a[...,c][m]*0.35 + color[c]*0.65).astype(np.uint8)
    return Image.fromarray(a)

L['lpel']=tint(Image.open('collar_pants_fix/_work/pelvis_poly.png'), (220,30,30))
L['lthL']=tint(L['lthL'], (30,180,40))
L['lthR']=tint(L['lthR'], (40,60,220))
L['ljer']=Image.open('collar_fix/parts/leather_jerkin_torso_collar.png').convert('RGBA')

def render(i):
    body=dict(A.rig.posed(P,i))
    le=A.posed_leather(P,L,i)
    layers=[]
    for n in A.ORDER:
        layers.append((n, le[n] if n in le else body[n]))
    im,c=A.rig.layers.composite(layers,bg=(242,242,242,255))
    return im.convert('RGB')

tiles=[]
for i in (0,4,8,12):
    im=render(i)
    tiles.append(im.crop((250,270,560,560)).resize((465,435)))
s=Image.new('RGB',(465*4,435))
for k,c in enumerate(tiles):
    s.paste(c,(k*465,0))
s.save('collar_pants_fix/_work/tint_crotch.png')
print('ok')

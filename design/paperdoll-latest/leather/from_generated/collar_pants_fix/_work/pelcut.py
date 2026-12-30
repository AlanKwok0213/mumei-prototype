import sys
sys.path.insert(0,'_work')
import assemble as A
import numpy as np
from PIL import Image, ImageDraw

P,L0=A.load()
jer=Image.open('collar_fix/parts/leather_jerkin_torso_collar.png').convert('RGBA')
col=Image.open('collar_fix/parts/leather_jerkin_collar_over.png').convert('RGBA')
pel=np.array(Image.open('collar_pants_fix/_work/pelvis_poly.png').convert('RGBA'))

def render(L,i):
    body=dict(A.rig.posed(P,i))
    le=A.posed_leather(P,L,i)
    Q=dict(P); Q['torso']=col
    le['lcol']=dict(A.rig.posed(Q,i))['torso']
    layers=[]
    for n in list(A.ORDER)+['lcol']:
        layers.append((n, le[n] if n in le else body[n]))
    im,c=A.rig.layers.composite(layers,bg=(242,242,242,255))
    return im.convert('RGB')

cuts=[385,395,405,413]
rows=[]
for cut in cuts:
    p=pel.copy()
    p[cut:,:,3]=0
    L=dict(L0); L['ljer']=jer; L['lpel']=Image.fromarray(p)
    tiles=[]
    for i in (0,4,8,12):
        im=render(L,i)
        c=im.crop((320,280,480,470)).resize((240,285), Image.LANCZOS)
        ImageDraw.Draw(c).text((3,3), f'cut{cut} f{i}', fill=(255,0,0))
        tiles.append(c)
    row=Image.new('RGB',(240*4,285))
    for k,t in enumerate(tiles): row.paste(t,(k*240,0))
    rows.append(row)
out=Image.new('RGB',(960,285*len(rows)))
for k,r in enumerate(rows): out.paste(r,(0,k*285))
out.save('collar_pants_fix/_work/pelcut.png')
print('done')

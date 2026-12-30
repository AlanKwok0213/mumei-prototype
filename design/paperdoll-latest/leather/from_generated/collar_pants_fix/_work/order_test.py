
import os, sys, traceback
os.chdir('/workspace/paperdoll_1228/leather_parts_1230/from_generated')
sys.path.insert(0,'_work')
import assemble as A
import numpy as np
from PIL import Image, ImageDraw

ORDER_NEW = [
    "uaR","faR","lbrR","haR",
    "briefs","lpel",
    "thR","lthR",
    "shR","lshR",
    "foR","lfoR",
    "torso","ljer",
    "neck","head",
    "shL","lshL",
    "foL","lfoL",
    "thL","lthL",
    "uaL","faL","lbrL","haL",
]

P,L=A.load()
j=Image.open('collar_pants_fix/_work/jerkin_collar_v5.png').convert('RGBA')
ov=Image.open('collar_pants_fix/_work/collar_over_v5.png').convert('RGBA')
L=dict(L)
L['ljer']=j
L['lcol']=ov

def render(i, order, collar=True):
    body=dict(A.rig.posed(P,i))
    le=A.posed_leather(P,L,i)
    if collar:
        Q=dict(P); Q['torso']=L['lcol']
        le['lcol']=dict(A.rig.posed(Q,i))['torso']
    layers=[]
    seq=list(order)+(['lcol'] if collar else [])
    for n in seq:
        layers.append((n, le[n] if n in le else body[n]))
    im,c=A.rig.layers.composite(layers,bg=(242,242,242,255))
    return im.convert('RGB')

sheet=Image.new('RGB',(4*300, 2*460),(255,255,255))
d=ImageDraw.Draw(sheet)
for k,i in enumerate((0,4,8,12)):
    old=render(i, A.ORDER, True)
    new=render(i, ORDER_NEW, True)
    old.save(f'collar_pants_fix/_work/ord_old_{i:02d}.png')
    new.save(f'collar_pants_fix/_work/ord_new_{i:02d}.png')
    sheet.paste(old.crop((230,250,560,760)).resize((280,430)), (k*300, 20))
    sheet.paste(new.crop((230,250,560,760)).resize((280,430)), (k*300, 480))
    d.text((k*300+4,4), f'old f{i}', fill=(0,0,0))
    d.text((k*300+4,464), f'neworder f{i}', fill=(0,0,0))
sheet.save('collar_pants_fix/_work/view/order_cmp.png')
print('saved', flush=True)

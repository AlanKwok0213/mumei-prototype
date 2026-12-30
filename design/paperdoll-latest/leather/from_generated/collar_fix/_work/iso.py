import sys
sys.path.insert(0,'_work')
import assemble as A
import numpy as np
from PIL import Image
P,L=A.load()
names=['lpel','lthL','lthR','lshL','lshR','ljer']
for i in (0,4):
    le=A.posed_leather(P,L,i)
    body=dict(A.rig.posed(P,i))
    tiles=[]
    for n in names:
        im=le[n]
        bg=Image.new('RGBA',im.size,(200,200,200,255)); bg.alpha_composite(im)
        tiles.append(bg.convert('RGB').crop((290,260,510,560)).resize((220,300)))
    # body silhouette
    sil=np.full((768,768,3),200,np.uint8)
    for n,col in [('briefs',(40,40,40)),('thL',(230,190,160)),('thR',(200,150,130)),('shL',(230,190,160)),('shR',(200,150,130)),('torso',(240,210,190))]:
        a=np.array(body[n])[...,3]>40
        sil[a]=col
    tiles.append(Image.fromarray(sil).crop((290,260,510,560)).resize((220,300)))
    out=Image.new('RGB',(220*len(tiles),300))
    for k,t in enumerate(tiles): out.paste(t,(k*220,0))
    out.save(f'collar_fix/_work/iso_{i:02d}.png')
print('done')

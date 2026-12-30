import sys
sys.path.insert(0,'_work')
import assemble as A
import numpy as np
from PIL import Image, ImageDraw
P,L=A.load()
J=A.rig.joints.joints
S=80; Z=3
rows=[0,4,8,12]
out=Image.new('RGB',(2*S*Z,4*S*Z))
for r,i in enumerate(rows):
    body=dict(A.rig.posed(P,i))
    le=A.posed_leather(P,L,i)
    j=J(i)
    for c,(th,sh,kn) in enumerate([('lthL','lshL','kneeL'),('lthR','lshR','kneeR')]):
        vis=np.full((768,768,3),235,np.uint8)
        bt=np.array(body[th[1:]])[...,3]>40
        bs=np.array(body[sh[1:]])[...,3]>40
        vis[bt|bs]=(210,180,160)
        t=np.array(le[th])[...,3]
        s=np.array(le[sh])[...,3]
        vis[t>40]=(150,90,50)
        vis[s>40]=(90,120,160)
        vis[(t>40)&(s>40)]=(120,40,140)
        # partial alpha
        vis[(t>5)&(t<=40)]=(255,180,0)
        vis[(s>5)&(s<=40)]=(255,220,0)
        x,y=j[kn]
        im=Image.fromarray(vis)
        d=ImageDraw.Draw(im); d.ellipse((x-3,y-3,x+3,y+3),outline=(255,0,0),width=2)
        crop=im.crop((int(x-S/2),int(y-S/2),int(x+S/2),int(y+S/2))).resize((S*Z,S*Z),Image.NEAREST)
        ImageDraw.Draw(crop).text((4,4),f'f{i} {kn}',fill=(255,0,0))
        out.paste(crop,(c*S*Z,r*S*Z))
out.save('collar_fix/_work/knee_alpha.png')
print('done')

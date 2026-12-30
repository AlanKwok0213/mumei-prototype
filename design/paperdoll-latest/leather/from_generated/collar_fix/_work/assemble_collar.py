import sys, os
sys.path.insert(0,'_work')
import assemble as A
import numpy as np
from PIL import Image, ImageDraw

os.makedirs('collar_fix/parts', exist_ok=True)
os.makedirs('collar_fix/frames', exist_ok=True)

j=np.array(Image.open('collar_fix/_work/jerkin_poly5.png').convert('RGBA'))
# drop background pixels copied onto the outer far-collar edge
for y,x in [(155,427),(155,428),(156,429)]:
    j[y,x,3]=0
Image.fromarray(j).save('collar_fix/parts/leather_jerkin_torso_collar.png')

# near shoulder collar overlay: portion of revised jerkin that lies over the camera-near shoulder
H,W=j.shape[:2]
yy,xx=np.mgrid[0:H,0:W]
col=(j[...,3]>0)&(xx<384)&(yy<178)
ov=j.copy()
ov[...,3]=np.where(col, j[...,3], 0)
Image.fromarray(ov).save('collar_fix/parts/leather_jerkin_collar_over.png')

P,L=A.load()
L=dict(L)
L['ljer']=Image.fromarray(j)
L['lcol']=Image.fromarray(ov)

def render(i, overlay=True):
    body=dict(A.rig.posed(P,i))
    le=A.posed_leather(P,L,i)
    Q=dict(P); Q['torso']=L['lcol']
    le['lcol']=dict(A.rig.posed(Q,i))['torso']
    layers=[]
    order=list(A.ORDER)+(['lcol'] if overlay else [])
    for n in order:
        layers.append((n, le[n] if n in le else body[n]))
    im,c=A.rig.layers.composite(layers,bg=(242,242,242,255))
    return im.convert('RGB')

frames=[]
for i in range(16):
    im=render(i, True)
    im.save(f'collar_fix/frames/frame_{i:02d}.png')
    frames.append(im)
frames[0].save('collar_fix/leather_run_assembled_still.png')
frames[0].save('collar_fix/leather_run_assembled.gif', save_all=True, append_images=frames[1:], duration=80, loop=0, disposal=2)

# parts view
bg=Image.new('RGBA',(W,H),(210,210,210,255))
bg.alpha_composite(Image.fromarray(j))
bg.convert('RGB').crop((310,120,460,330)).resize((450,630), Image.NEAREST).save('collar_fix/jerkin_parts_view.png')

# collar crops: source vs previous assembled vs revised assembled
src=Image.open('collar_fix/_work/src_on_jerkin.png').convert('RGB')
prev=[Image.open(f'frames/frame_{i:02d}.png').convert('RGB') for i in (0,4,8,12)]
new=[frames[i] for i in (0,4,8,12)]
# source collar crop in jerkin space is not posed; show source collar separately
sc=src.crop((320,125,450,205)).resize((390,240), Image.LANCZOS)
rows=[]
for k,i in enumerate((0,4,8,12)):
    a=prev[k].crop((310,100,480,230)).resize((340,260), Image.LANCZOS)
    b=new[k].crop((310,100,480,230)).resize((340,260), Image.LANCZOS)
    row=Image.new('RGB',(340*2+8,280),(255,255,255))
    row.paste(a,(0,20)); row.paste(b,(348,20))
    d=ImageDraw.Draw(row)
    d.text((4,4), f'previous f{i}', fill=(0,0,0))
    d.text((352,4), f'revised f{i}', fill=(0,0,0))
    rows.append(row)
sheet=Image.new('RGB',(rows[0].width, 250+sum(r.height for r in rows)), (255,255,255))
sheet.paste(sc,(0,8))
ImageDraw.Draw(sheet).text((400,8),'source collar (jerkin space)', fill=(0,0,0))
y=250
for r in rows:
    sheet.paste(r,(0,y)); y+=r.height
sheet.save('collar_fix/collar_compare.png')
print('saved collar outputs')

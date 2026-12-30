
import os, sys
os.chdir('/workspace/paperdoll_1228/leather_parts_1230/from_generated')
sys.path.insert(0,'_work')
import assemble as A
from PIL import Image, ImageDraw
import numpy as np

def flat_arr(a, bg=(220,220,220)):
    al=a[...,3:4]/255.
    return (a[...,:3]*al + np.array(bg)*(1-al)).astype(np.uint8)

parts={}
for n in ['leather_trousers_pelvis_briefs','leather_trousers_thigh_imgL','leather_trousers_thigh_imgR','leather_trousers_shin_imgL','leather_trousers_shin_imgR']:
    parts[n]=np.array(Image.open(f'parts/{n}.png').convert('RGBA'))

# composite rest: far thigh, pelvis, near thigh
canvas=np.zeros((768,768,4),np.uint8)
def over(dst, src):
    a=src[...,3:4]/255.
    dst[...,:3]=(src[...,:3]*a + dst[...,:3]*(1-a)).astype(np.uint8)
    dst[...,3]=np.clip(src[...,3] + dst[...,3]*(1-a[...,0]),0,255).astype(np.uint8)
    return dst
over(canvas, parts['leather_trousers_thigh_imgR'])
over(canvas, parts['leather_trousers_pelvis_briefs'])
over(canvas, parts['leather_trousers_thigh_imgL'])
Image.fromarray(flat_arr(canvas)).crop((300,280,480,540)).resize((360,520), Image.NEAREST).save('collar_pants_fix/_work/view/rest_crotch.png')

# individual pelvis
Image.fromarray(flat_arr(parts['leather_trousers_pelvis_briefs'])).crop((310,280,470,400)).resize((480,360), Image.NEAREST).save('collar_pants_fix/_work/view/pelvis_only.png')

# body briefs
b=np.array(Image.open('/workspace/paperdoll_1228/self_rig_inplace_run/v23/parts/briefs.png').convert('RGBA'))
Image.fromarray(flat_arr(b)).crop((310,280,470,420)).resize((480,420), Image.NEAREST).save('collar_pants_fix/_work/view/body_briefs.png')
print('briefs bbox', np.where(b[...,3]>10)[1].min(), np.where(b[...,3]>10)[0].min(), np.where(b[...,3]>10)[1].max(), np.where(b[...,3]>10)[0].max())

import sys
sys.path.insert(0,'/workspace/mumei-combat-blueprint/start/v6')
import title_v8 as t8
from common import *
import numpy as np, cv2
from PIL import Image
SS=(W*S,H*S)
src=np.array(Image.open('v7_bg_gen1.jpg').convert('RGB')).astype(float)
m=np.load('v9_mask.npy').astype(np.float32)
a=cv2.GaussianBlur(m,(0,0),0.8)[...,None]
def comp(bgfile):
    bg=np.array(Image.open(bgfile).convert('RGB').resize((1280,720),Image.LANCZOS)).astype(float)
    o=(src*a+bg*(1-a)).clip(0,255).astype(np.uint8)
    return Image.fromarray(o).resize(SS,Image.LANCZOS)
bgs={'a':None,'b':'v9_bg_b2.jpg','c':'v9_bg_c.jpg','d':'v9_bg_d.jpg'}
origBG=t8.BG
for k,f in bgs.items():
    t8.BG = origBG if f is None else comp(f)
    out,box=t8.build('c')
    out.save(f'01_title_start_v9{k}.png')
    print(k,out.size)
t8.BG=origBG
v8c=np.array(Image.open('01_title_start_v8c.png').convert('RGB')).astype(int)
v9a=np.array(Image.open('01_title_start_v9a.png').convert('RGB')).astype(int)
print('v9a vs v8c maxdiff',np.abs(v8c-v9a).max())

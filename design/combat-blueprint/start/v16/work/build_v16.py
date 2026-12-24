
import numpy as np, cv2, shutil, os
from PIL import Image
ROOT='/workspace/mumei-combat-blueprint/start'
V15=ROOT+'/v15'; V16=ROOT+'/v16'; C=V16+'/chars'
os.makedirs(C,exist_ok=True)
for p in ['01_title_start','03_settings','06_banner']:
    shutil.copyfile(f'{V15}/{p}_v15.png', f'{V16}/{p}_v16.png')
cut={k:np.asarray(Image.open(f'{C}/char_v16_{k}.png').convert('RGBA')).astype(np.float32) for k in ['japanese','european','chinese']}
PAD=40
BG=(206,190,158)

def paste(page, c, s, x, y):
    Wd=int(round(c.shape[1]*s)); Hd=int(round(c.shape[0]*s))
    t=cv2.resize(c,(Wd,Hd),interpolation=cv2.INTER_AREA).astype(np.float32)
    x0=max(x,0); y0=max(y,0); x1=min(x+Wd,page.shape[1]); y1=min(y+Hd,page.shape[0])
    tt=t[y0-y:y1-y, x0-x:x1-x]; a=tt[...,3:]/255.0
    page[y0:y1,x0:x1]=page[y0:y1,x0:x1]*(1-a)+tt[...,:3]*a
    return page, (x0,y0,x1,y1)

def portrait_bg(page,cx,cy,rin):
    yy,xx=np.mgrid[0:page.shape[0],0:page.shape[1]]
    dist=np.sqrt((xx-cx)**2+(yy-cy)**2)
    inside=np.clip(rin+0.5-dist,0,1)
    for ch in range(3): page[...,ch]=page[...,ch]*(1-inside)+BG[ch]*inside
    return page, inside

def portrait(page,cx,cy,rin,k,s,px,py):
    page,inside=portrait_bg(page,cx,cy,rin)
    c=cut[k]
    Wd=int(round(c.shape[1]*s)); Hd=int(round(c.shape[0]*s))
    t=cv2.resize(c,(Wd,Hd),interpolation=cv2.INTER_AREA)
    canvas=np.zeros(page.shape[:2]+(4,),np.float32)
    x0=max(px,0); y0=max(py,0); x1=min(px+Wd,page.shape[1]); y1=min(py+Hd,page.shape[0])
    canvas[y0:y1,x0:x1]=t[y0-py:y1-py,x0-px:x1-px]
    a=canvas[...,3]/255.0*inside
    for ch in range(3): page[...,ch]=page[...,ch]*(1-a)+canvas[...,ch]*a
    # check clipping by circle: hood pixels outside circle
    lost=((canvas[...,3]>128)&(inside<0.5)).sum()
    top=np.nonzero((canvas[...,3]>128).any(1))[0].min()
    print('portrait',k,'lost_outside_circle',lost,'char top y',top,'circle top',cy-rin)
    return page

# ---- 02 load: start from v15 page, repaint circles, paste v16 with v15 transforms shifted by pad ----
L=np.asarray(Image.open(f'{V15}/02_load_game_v15.png').convert('RGB')).astype(np.float32)
loads=[(426,270,'japanese',0.5260327868852459,316,220),
       (428,458,'european',0.46744736842105256,323,408),
       (428,640,'chinese',0.5260327868852459,322,590)]
for cx,cy,k,s,px,py in loads:
    L=portrait(L,cx,cy,57.3,k,s,px,int(round(py-PAD*s)))
Image.fromarray(L.clip(0,255).astype(np.uint8)).save(f'{V16}/02_load_game_v16.png')

# ---- 04 identity: remove v15 summary char by diffing against v12 background ----
I15=np.asarray(Image.open(f'{V15}/04_identity_v15.png').convert('RGB')).astype(np.float32)
s2=0.3344378698224852; x2=1476; y2=296
# background: inpaint region of union of old v15 char and new char
v15jp=np.asarray(Image.open(f'{V15}/chars/char_v15_japanese.png').convert('RGBA')).astype(np.float32)
def alpha_at(c,s,x,y,shape):
    Wd=int(round(c.shape[1]*s)); Hd=int(round(c.shape[0]*s))
    t=cv2.resize(c,(Wd,Hd),interpolation=cv2.INTER_AREA)
    A=np.zeros(shape[:2],np.float32)
    x0=max(x,0); y0=max(y,0); x1=min(x+Wd,shape[1]); y1=min(y+Hd,shape[0])
    A[y0:y1,x0:x1]=t[y0-y:y1-y,x0-x:x1-x,3]/255.0
    return A
Aold=alpha_at(v15jp,s2,x2,y2,I15.shape)
Anew=alpha_at(cut['japanese'],s2,x2,int(round(y2-PAD*s2)),I15.shape)
m=cv2.dilate(((Aold>0.02)|(Anew>0.02)).astype(np.uint8),np.ones((5,5),np.uint8))
bg=cv2.inpaint(I15.clip(0,255).astype(np.uint8),m*255,7,cv2.INPAINT_TELEA).astype(np.float32)
bg,_=paste(bg,cut['japanese'],s2,x2,int(round(y2-PAD*s2)))
Image.fromarray(bg.clip(0,255).astype(np.uint8)).save(f'{V16}/04_identity_v16.png')
np.save('id_mask.npy',m)

# ---- 05 appearance ----
P=np.asarray(Image.open(f'{V15}/05_appearance_v15.png').convert('RGB')).copy()
orig=P.copy()
s=0.4976170752324598; x=352; y=266
Aold=alpha_at(v15jp,s,x,y,P.shape)
yy=int(round(y-PAD*s))+8  # shift down 8px so hood apex keeps the v15 gap under the name plate
Anew=alpha_at(cut['japanese'],s,x,yy,P.shape)
m=cv2.dilate(((Aold>0.02)|(Anew>0.02)).astype(np.uint8),np.ones((5,5),np.uint8))
m[:252,:]=0  # protect only rows above the name-plate bottom (~250); hood apex is at ~258
bg=cv2.inpaint(P,m*255,7,cv2.INPAINT_TELEA)
bgf=bg.astype(np.float32)
bgf,_=paste(bgf,cut['japanese'],s,x,yy)
bgf[:252,328:644]=orig[:252,328:644]
Image.fromarray(bgf.clip(0,255).astype(np.uint8)).save(f'{V16}/05_appearance_v16.png')
np.save('app_mask.npy',m)
top=np.nonzero((Anew>0.5).any(1))[0].min()
print('appearance new char top',top,'placed y',yy)
print('done')

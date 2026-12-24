
import numpy as np, cv2, shutil, os
from PIL import Image, ImageDraw, ImageFont
ROOT='/workspace/mumei-combat-blueprint/start'
V12=ROOT+'/v12'; V13=ROOT+'/v13'; W=V13+'/work'; C=V13+'/chars'
os.makedirs(C,exist_ok=True)
FONT='/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc'
def font(sz): return ImageFont.truetype(FONT, sz, index=3)  # TC

cuts={'jp':'jp_ab2_cut.png','eu':'eu_ab1_cut.png','cn':'cn_ab2_cut.png'}
names={'jp':'char_v13_japanese','eu':'char_v13_european','cn':'char_v13_chinese'}
for k,f in cuts.items():
    shutil.copyfile(W+'/'+f, C+'/'+names[k]+'.png')
cut={k:np.asarray(Image.open(C+'/'+names[k]+'.png').convert('RGBA')).astype(np.float32) for k in cuts}

# ---------- pages ----------
for p in ['01_title_start','03_settings','06_banner']:
    shutil.copyfile(f'{V12}/{p}_v12.png', f'{V13}/{p}_v13.png')

heads={'jp':(1,111,269),'eu':(1,117,278),'cn':(1,106,266)}
BG=(206,190,158)
def portrait(page, cx, cy, rin, key, hood_frac, top_gap):
    c=cut[key]; top,hx0,hx1=heads[key]
    hw=hx1-hx0+1
    s=(2*rin*hood_frac)/hw
    Wd=int(round(c.shape[1]*s)); Hd=int(round(c.shape[0]*s))
    t=cv2.resize(c,(Wd,Hd),interpolation=cv2.INTER_AREA)
    hcx=((hx0+hx1)/2)*s
    px=int(round(cx-hcx)); py=int(round(cy-rin+top_gap - top*s))
    yy,xx=np.mgrid[0:page.shape[0],0:page.shape[1]]
    dist=np.sqrt((xx-cx)**2+(yy-cy)**2)
    inside=np.clip(rin+0.5-dist,0,1)
    for ch in range(3):
        page[...,ch]=page[...,ch]*(1-inside)+BG[ch]*inside
    canvas=np.zeros(page.shape[:2]+(4,),np.float32)
    x0=max(px,0); y0=max(py,0); x1=min(px+Wd,page.shape[1]); y1=min(py+Hd,page.shape[0])
    canvas[y0:y1,x0:x1]=t[y0-py:y1-py, x0-px:x1-px]
    a=canvas[...,3]/255.0*inside
    for ch in range(3):
        page[...,ch]=page[...,ch]*(1-a)+canvas[...,ch]*a
    return page

def placed_alpha(c, s, x, y, shape):
    Wd=int(round(c.shape[1]*s)); Hd=int(round(c.shape[0]*s))
    t=cv2.resize(c,(Wd,Hd),interpolation=cv2.INTER_AREA)
    A=np.zeros(shape[:2],np.float32); A[y:y+Hd,x:x+Wd]=t[...,3]/255.0
    return A
def paste(page, c, s, x, y):
    Wd=int(round(c.shape[1]*s)); Hd=int(round(c.shape[0]*s))
    t=cv2.resize(c,(Wd,Hd),interpolation=cv2.INTER_AREA).astype(np.float32)
    x0=max(x,0); y0=max(y,0); x1=min(x+Wd,page.shape[1]); y1=min(y+Hd,page.shape[0])
    tt=t[y0-y:y1-y, x0-x:x1-x]; a=tt[...,3:]/255.0
    page[y0:y1,x0:x1]=page[y0:y1,x0:x1]*(1-a)+tt[...,:3]*a
    return page
def torso(c):
    a=c[...,3]>128; ys,xs=np.where(a); H=c.shape[0]
    b=(ys>0.35*H)&(ys<0.6*H); return np.median(xs[b])

# 02 load
L=np.asarray(Image.open(f'{V12}/02_load_game_v12.png').convert('RGB')).astype(np.float32)
for (cx,cy,k) in [(426,270,'jp'),(428,458,'eu'),(428,640,'cn')]:
    portrait(L,cx,cy,57.3,k,0.72,5)
Image.fromarray(L.clip(0,255).astype(np.uint8)).save(f'{V13}/02_load_game_v13.png')

old=np.asarray(Image.open(f'{V12}/chars/char_uo_japanese.png').convert('RGBA'))
new=cut['jp']
# 04 identity
I=np.asarray(Image.open(f'{V12}/04_identity_v12.png').convert('RGB')).copy()
A2=placed_alpha(old,0.36,1476,296,I.shape)
m2=cv2.dilate((A2>0.02).astype(np.uint8),np.ones((5,5),np.uint8))
bg2=cv2.inpaint(I,m2*255,7,cv2.INPAINT_TELEA).astype(np.float32)
oldH2=(1100-1)*0.36; oldBot2=296+1101*0.36
s2=oldH2/(1068-1); y2=int(round(oldBot2-1069*s2))
x2=int(round(1476+torso(old)*0.36-torso(new)*s2))
paste(bg2,new,s2,x2,y2)
for (cx,cy,k) in [(382,376,'jp'),(658,376,'eu'),(934,376,'cn')]:
    portrait(bg2,cx,cy,46.6,k,0.72,4)
Image.fromarray(bg2.clip(0,255).astype(np.uint8)).save(f'{V13}/04_identity_v13.png')

# 05 appearance
P=np.asarray(Image.open(f'{V12}/05_appearance_v12.png').convert('RGB')).copy()
orig=P.copy()
A=placed_alpha(old,0.581,344,216,P.shape)
m=cv2.dilate((A>0.02).astype(np.uint8),np.ones((5,5),np.uint8))
bg=cv2.inpaint(P,m*255,7,cv2.INPAINT_TELEA)
bg[:263,328:644]=orig[:263,328:644]
oldH=(1100-1)*0.581; oldBot=216+1101*0.581
s=oldH/(1068-1); y=int(round(oldBot-1069*s))
x=int(round(344+torso(old)*0.581-torso(new)*s))
bgf=bg.astype(np.float32)
paste(bgf,new,s,x,y)
bgf[:263,328:644]=orig[:263,328:644]
Image.fromarray(bgf.clip(0,255).astype(np.uint8)).save(f'{V13}/05_appearance_v13.png')

# ---------- lineup ----------
labels={'jp':'日本　·　起始：木刀','eu':'歐洲　·　起始：木棍','cn':'中國　·　起始：木杖'}
LW,LH=1920,1240
lin=Image.new('RGB',(LW,LH),(232,222,196))
d=ImageDraw.Draw(lin)
d.text((LW//2,60),'《無銘之途》起始平民角色 v13',font=font(52),fill=(60,40,25),anchor='mm')
target_h=980
for i,k in enumerate(['jp','eu','cn']):
    im=Image.open(C+'/'+names[k]+'.png').convert('RGBA')
    sc=target_h/im.height
    im=im.resize((int(round(im.width*sc)),target_h),Image.LANCZOS)
    cx=LW//6*(2*i+1)
    lin.paste(im,(cx-im.width//2,130),im)
    d.text((cx,1175),labels[k],font=font(44),fill=(60,40,25),anchor='mm')
lin.save(C+'/chars_v13_lineup.png')
print('done')

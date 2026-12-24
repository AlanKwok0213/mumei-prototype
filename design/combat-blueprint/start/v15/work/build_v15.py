import numpy as np, cv2, shutil, os
from PIL import Image, ImageDraw, ImageFont
ROOT='/workspace/mumei-combat-blueprint/start'
V14X=ROOT+'/v14'
V12=ROOT+'/v12'; V13=ROOT+'/v13'; V14=ROOT+'/v15'; W=V14+'/work'; C=V14+'/chars'
os.makedirs(C,exist_ok=True)
FONT='/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc'
def font(sz): return ImageFont.truetype(FONT, sz, index=3)

names={'jp':'char_v15_japanese','eu':'char_v15_european','cn':'char_v15_chinese'}
for k in names: shutil.copyfile(f'{W}/{k}_v15_cut.png', f'{C}/{names[k]}.png')
cut={k:np.asarray(Image.open(f'{C}/{names[k]}.png').convert('RGBA')).astype(np.float32) for k in names}

for p in ['01_title_start','03_settings','06_banner']:
    shutil.copyfile(f'{V14X}/{p}_v14.png', f'{V14}/{p}_v15.png')

BG=(206,190,158)
def headinfo(c):
    a=c[...,3]>128; H=c.shape[0]
    top=np.where(a.any(1))[0].min()
    best=0; bx=None
    for y in range(top+int(0.04*H), top+int(0.15*H)):
        row=np.where(a[y])[0]; w=row.max()-row.min()+1
        if w>best: best=w; bx=(row.min(),row.max())
    return top,(bx[0]+bx[1])/2,best

def portrait(page,cx,cy,rin,key,head_frac,top_gap):
    c=cut[key]; top,hcx,hw=headinfo(c)
    s=(2*rin*head_frac)/hw
    Wd=int(round(c.shape[1]*s)); Hd=int(round(c.shape[0]*s))
    t=cv2.resize(c,(Wd,Hd),interpolation=cv2.INTER_AREA)
    px=int(round(cx-hcx*s)); py=int(round(cy-rin+top_gap-top*s))
    yy,xx=np.mgrid[0:page.shape[0],0:page.shape[1]]
    dist=np.sqrt((xx-cx)**2+(yy-cy)**2)
    inside=np.clip(rin+0.5-dist,0,1)
    for ch in range(3): page[...,ch]=page[...,ch]*(1-inside)+BG[ch]*inside
    canvas=np.zeros(page.shape[:2]+(4,),np.float32)
    x0=max(px,0); y0=max(py,0); x1=min(px+Wd,page.shape[1]); y1=min(py+Hd,page.shape[0])
    canvas[y0:y1,x0:x1]=t[y0-py:y1-py,x0-px:x1-px]
    a=canvas[...,3]/255.0*inside
    for ch in range(3): page[...,ch]=page[...,ch]*(1-a)+canvas[...,ch]*a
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

HF={'jp':0.56,'eu':0.62,'cn':0.56};TG=8
# 02 load
L=np.asarray(Image.open(f'{V12}/02_load_game_v12.png').convert('RGB')).astype(np.float32)
for (cx,cy,k) in [(426,270,'jp'),(428,458,'eu'),(428,640,'cn')]:
    portrait(L,cx,cy,57.3,k,HF[k],TG)
Image.fromarray(L.clip(0,255).astype(np.uint8)).save(f'{V14}/02_load_game_v15.png')

old=np.asarray(Image.open(f'{V12}/chars/char_uo_japanese.png').convert('RGBA'))
new=cut['jp']

# ---- identity cards: remove portraits, centre text ----
def clean_cards(I):
    src=I.copy()
    H,Wd=src.shape[:2]
    yy,xx=np.mgrid[0:H,0:Wd]
    cards=[dict(nm='jp',cx=382,inner=(329,309,562,444),red=True,tx=(444,562)),
           dict(nm='eu',cx=658,inner=(603,308,840,444),red=False,tx=(720,840)),
           dict(nm='cn',cx=934,inner=(879,308,1116,444),red=False,tx=(996,1114))]
    out=src.astype(np.float32).copy()
    lum=src.astype(int).mean(2)
    for c in cards:
        cx=c['cx']; ix0,iy0,ix1,iy1=c['inner']
        dist=np.sqrt((xx-cx)**2+(yy-376)**2)
        m=(dist<62)
        m[(yy<iy0)|(yy>iy1)|(xx<ix0)|(xx>ix1)]=False
        m=m.astype(np.uint8)
        tx0,tx1=c['tx']
        tm=np.zeros((H,Wd),np.uint8)
        sub=lum[326:426,tx0:tx1]
        tm[326:426,tx0:tx1]=((sub>140) if c['red'] else (sub<120)).astype(np.uint8)
        tm=cv2.dilate(tm,np.ones((7,7),np.uint8))
        allm=np.maximum(m,tm)
        known=(1-allm).astype(np.float32)
        interior=np.zeros((H,Wd),np.float32); interior[iy0:iy1+1,ix0:ix1+1]=1
        known*=interior
        sig=18
        den=cv2.GaussianBlur(known,(0,0),sig)
        est=np.zeros_like(out)
        for ch in range(3):
            est[...,ch]=cv2.GaussianBlur(src[...,ch].astype(np.float32)*known,(0,0),sig)/np.maximum(den,1e-6)
        mf=cv2.GaussianBlur(allm.astype(np.float32),(0,0),1.0)[...,None]
        out=out*(1-mf)+est*mf
        c['tm']=tm
    res=out.copy()
    for c in cards:
        ix0,iy0,ix1,iy1=c['inner']; ccx=(ix0+ix1)/2
        tx0,tx1=c['tx']
        if c['red']:
            al=np.clip((lum-95)/(205-95),0,1)
        else:
            al=np.clip((185-lum)/(185-55),0,1)
        tmr=cv2.dilate((c['tm']>0).astype(np.uint8),np.ones((3,3),np.uint8))>0
        al=np.where(tmr,al,0)
        sub=lum[326:426,tx0:tx1]
        core=((sub>150) if c['red'] else (sub<110))
        ys,xs=np.where(core)
        bx0,bx1=xs.min()+tx0,xs.max()+tx0
        dx=int(round(ccx-(bx0+bx1)/2))
        print('card',c['nm'],'dx',dx)
        for Y in range(320,432):
            for X in range(tx0-6,tx1+6):
                a=al[Y,X]
                if a>0:
                    Xn=X+dx
                    res[Y,Xn]=res[Y,Xn]*(1-a)+src[Y,X]*a
    res=np.clip(res,0,255)
    # known tiny speck on jp card (leftover of old text edge)
    for (Y,X) in [(395,538),(395,539),(395,540),(395,541)]:
        if res[Y,X].mean()>70: res[Y,X]=res[Y-4,X]
    return res

# 04 identity
I=np.asarray(Image.open(f'{V12}/04_identity_v12.png').convert('RGB')).copy()
A2=placed_alpha(old,0.36,1476,296,I.shape)
m2=cv2.dilate((A2>0.02).astype(np.uint8),np.ones((5,5),np.uint8))
bg2=cv2.inpaint(I,m2*255,7,cv2.INPAINT_TELEA).astype(np.float32)
oldH2=(1100-1)*0.36; oldBot2=296+1101*0.36
s2=oldH2/(new.shape[0]-2); y2=int(round(oldBot2-new.shape[0]*s2))
x2=int(round(1476+torso(old)*0.36-torso(new)*s2))
print('sum',s2,x2,y2)
paste(bg2,new,s2,x2,y2)
bg2=clean_cards(bg2.clip(0,255).astype(np.uint8))
Image.fromarray(bg2.clip(0,255).astype(np.uint8)).save(f'{V14}/04_identity_v15.png')

# 05 appearance
P=np.asarray(Image.open(f'{V12}/05_appearance_v12.png').convert('RGB')).copy()
orig=P.copy()
A=placed_alpha(old,0.581,344,216,P.shape)
m=cv2.dilate((A>0.02).astype(np.uint8),np.ones((5,5),np.uint8))
bg=cv2.inpaint(P,m*255,7,cv2.INPAINT_TELEA)
bg[:263,328:644]=orig[:263,328:644]
oldBot=216+1101*0.581
top_target=int(__import__('os').environ.get('TOP','267'))
s=(oldBot-top_target)/(new.shape[0]-2); y=int(round(oldBot-new.shape[0]*s))
x=int(round(344+torso(old)*0.581-torso(new)*s))
print('app',s,x,y)
bgf=bg.astype(np.float32)
paste(bgf,new,s,x,y)
bgf[:263,328:644]=orig[:263,328:644]
Image.fromarray(bgf.clip(0,255).astype(np.uint8)).save(f'{V14}/05_appearance_v15.png')
print('done')

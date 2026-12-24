from PIL import Image
import numpy as np, cv2
src=np.asarray(Image.open('../../v12/04_identity_v12.png').convert('RGB')).copy()
H,W=src.shape[:2]
yy,xx=np.mgrid[0:H,0:W]
cards=[dict(nm='jp',cx=382,inner=(329,309,562,444),red=True,tx=(444,562)),
       dict(nm='eu',cx=658,inner=(603,308,840,444),red=False,tx=(720,840)),
       dict(nm='cn',cx=934,inner=(879,308,1116,444),red=False,tx=(996,1114))]
out=src.copy()
for c in cards:
    cx=c['cx']; ix0,iy0,ix1,iy1=c['inner']
    dist=np.sqrt((xx-cx)**2+(yy-376)**2)
    m=(dist<62)
    m[(yy<iy0)|(yy>iy1)|(xx<ix0)|(xx>ix1)]=False
    m=m.astype(np.uint8)
    # text mask
    tx0,tx1=c['tx']
    lum=src.astype(int).mean(2)
    tm=np.zeros((H,W),np.uint8)
    sub=lum[326:426,tx0:tx1]
    tm[326:426,tx0:tx1]=((sub>140) if c['red'] else (sub<120)).astype(np.uint8)
    tm=cv2.dilate(tm,np.ones((7,7),np.uint8))
    allm=np.maximum(m,tm)
    # estimate background: mask out, fill holes by normalized convolution with large gaussian
    known=(1-allm).astype(np.float32)
    # restrict known to card interior
    interior=np.zeros((H,W),np.float32); interior[iy0:iy1+1,ix0:ix1+1]=1
    known*=interior
    est=np.zeros_like(src,np.float32)
    sig=18
    den=cv2.GaussianBlur(known,(0,0),sig)
    for ch in range(3):
        est[...,ch]=cv2.GaussianBlur(src[...,ch]*known,(0,0),sig)/np.maximum(den,1e-6)
    # blend: replace masked pixels with estimate
    mf=cv2.GaussianBlur(allm.astype(np.float32),(0,0),1.0)[...,None]
    out=out*(1-mf)+est*mf
    c['tm']=tm; c['lum']=lum
out=np.clip(out,0,255)
# paste text
res=out.copy()
for c in cards:
    ix0,iy0,ix1,iy1=c['inner']; ccx=(ix0+ix1)/2
    tx0,tx1=c['tx']; lum=c['lum']
    sub=lum[326:426,tx0:tx1]
    core=((sub>150) if c['red'] else (sub<110))
    ys,xs=np.where(core)
    bx0,bx1=xs.min()+tx0,xs.max()+tx0
    dx=int(round(ccx-(bx0+bx1)/2))
    print(c['nm'],'inner center',ccx,'text',bx0,bx1,'dx',dx)
    if c['red']:
        bgref=None
    alpha=np.zeros((H,W),np.float32)
    # alpha from local background estimate difference
    L=lum
    if c['red']:
        al=np.clip((L-95)/(205-95),0,1)
    else:
        al=np.clip((185-L)/(185-55),0,1)
    tmr=cv2.dilate((c['tm']>0).astype(np.uint8),np.ones((3,3),np.uint8))>0
    al=np.where(tmr,al,0)
    for Y in range(320,432):
        for X in range(tx0-6,tx1+6):
            a=al[Y,X]
            if a>0:
                Xn=X+dx
                res[Y,Xn]=res[Y,Xn]*(1-a)+src[Y,X]*a
Image.fromarray(res.clip(0,255).astype(np.uint8)).save('cards_test2.png')
Image.fromarray(res.clip(0,255).astype(np.uint8)).crop((310,295,1135,465)).resize((1650,340),Image.LANCZOS).save('cards_test2_big.png')

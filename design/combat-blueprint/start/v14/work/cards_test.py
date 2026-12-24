from PIL import Image
import numpy as np, cv2
src=np.asarray(Image.open('../../v12/04_identity_v12.png').convert('RGB')).copy()
H,W=src.shape[:2]
yy,xx=np.mgrid[0:H,0:W]
cards=[('jp',382,(445.0),True),('eu',658,(719.5),False),('cn',934,(995.5),False)]
out=src.copy()
for nm,cx,ccx,red in cards:
    dist=np.sqrt((xx-cx)**2+(yy-376)**2)
    m=((dist<60.5)|( (xx>cx)&(yy>376)&(dist<64) ) | ((xx>cx-10)&(yy>376+30)&(dist<63))).astype(np.uint8)
    # restrict to card interior
    m[(yy<309)|(yy>444)]=0
    filled=cv2.inpaint(out,m*255,9,cv2.INPAINT_TELEA)
    # smooth the inpainted region a bit to remove streaks, keep outside
    sm=cv2.GaussianBlur(filled,(0,0),4)
    mf=cv2.GaussianBlur(m.astype(np.float32),(0,0),1.5)[...,None]
    filled=(filled*(1-mf)+sm*mf).astype(np.uint8)
    out=np.where(m[...,None]>0,filled,out)
    # text: move
    if red:
        tm=(out[328:424,444:562].astype(int).mean(2)>150)
    else:
        tm=(out[328:424,720 if nm=='eu' else 996: 840 if nm=='eu' else 1114].astype(int).mean(2)<110)
    tx0,tx1=(444,562) if red else ((720,840) if nm=='eu' else (996,1114))
    sub=out[328:424,tx0:tx1].astype(int)
    lum=sub.mean(2)
    tm = lum>150 if red else lum<110
    ys,xs=np.where(tm)
    bx0,bx1=xs.min()+tx0,xs.max()+tx0
    tcx=(bx0+bx1)/2
    dx=int(round(ccx-tcx))
    print(nm,'text',bx0,bx1,'dx',dx)
    block=src[328:424,tx0:tx1].copy()
    # erase old text by filling from card bg: use inpaint on text mask dilated
    tmask=np.zeros((H,W),np.uint8); tmask[328:424,tx0:tx1]=cv2.dilate(tm.astype(np.uint8),np.ones((5,5),np.uint8))
    out=cv2.inpaint(out,tmask*255,5,cv2.INPAINT_TELEA)
    # paste text pixels with alpha
    if red:
        alpha=np.clip((lum-110)/(200-110),0,1)
    else:
        alpha=np.clip((170-lum)/(170-60),0,1)
    alpha=np.where(cv2.dilate(tm.astype(np.uint8),np.ones((3,3),np.uint8))>0,alpha,0)
    for Y in range(328,424):
        for X in range(tx0,tx1):
            al=alpha[Y-328,X-tx0]
            if al>0:
                Xn=X+dx
                out[Y,Xn]=(out[Y,Xn]*(1-al)+src[Y,X]*al).astype(np.uint8)
Image.fromarray(out).save('cards_test.png')
Image.fromarray(out).crop((310,295,1135,465)).resize((1650,340),Image.LANCZOS).save('cards_test_big.png')

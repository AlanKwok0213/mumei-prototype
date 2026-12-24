import numpy as np, cv2, sys
from PIL import Image
BG=(206,190,158)
cut={k:np.asarray(Image.open(f'{k}_cut.png').convert('RGBA')).astype(np.float32) for k in ['jp','eu','cn']}
def headinfo(c):
    a=c[...,3]>128; H=c.shape[0]
    top=np.where(a.any(1))[0].min()
    best=0;bx=None
    for y in range(top+int(0.04*H), top+int(0.15*H)):
        row=np.where(a[y])[0]
        # exclude stray? take overall
        w=row.max()-row.min()+1
        if w>best: best=w; bx=(row.min(),row.max())
    return top,(bx[0]+bx[1])/2,best
for k in cut: print(k,headinfo(cut[k]))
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
hf=float(sys.argv[1]); tg=float(sys.argv[2])
L=np.asarray(Image.open('../../v12/02_load_game_v12.png').convert('RGB')).astype(np.float32)
for (cx,cy,k) in [(426,270,'jp'),(428,458,'eu'),(428,640,'cn')]:
    portrait(L,cx,cy,57.3,k,hf,tg)
Image.fromarray(L.clip(0,255).astype(np.uint8)).crop((350,195,510,715)).save(f'pp_load_{hf}_{tg}.png')

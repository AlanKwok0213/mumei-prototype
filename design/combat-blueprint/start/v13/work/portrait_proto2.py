
import numpy as np, cv2
from PIL import Image
cuts={k:np.asarray(Image.open(f).convert('RGBA')).astype(np.float32) for k,f in [('jp','jp_ab2_cut.png'),('eu','eu_ab1_cut.png'),('cn','cn_ab2_cut.png')]}
heads={'jp':(1,111,269),'eu':(1,117,278),'cn':(1,106,266)}
BG=(206,190,158)
def portrait(page, cx, cy, rin, key, hood_frac, top_gap):
    c=cuts[key]; top,hx0,hx1=heads[key]
    hw=hx1-hx0+1
    s=(2*rin*hood_frac)/hw
    W=int(round(c.shape[1]*s)); H=int(round(c.shape[0]*s))
    t=cv2.resize(c,(W,H),interpolation=cv2.INTER_AREA)
    hcx=((hx0+hx1)/2)*s
    px=int(round(cx-hcx)); py=int(round(cy-rin+top_gap - top*s))
    # fill interior
    yy,xx=np.mgrid[0:page.shape[0],0:page.shape[1]]
    dist=np.sqrt((xx-cx)**2+(yy-cy)**2)
    inside=np.clip(rin+0.5-dist,0,1)
    for ch in range(3):
        page[...,ch]=page[...,ch]*(1-inside)+BG[ch]*inside
    # paste
    canvas=np.zeros(page.shape[:2]+(4,),np.float32)
    x0=max(px,0); y0=max(py,0); x1=min(px+W,page.shape[1]); y1=min(py+H,page.shape[0])
    canvas[y0:y1,x0:x1]=t[y0-py:y1-py, x0-px:x1-px]
    a=canvas[...,3]/255.0*inside
    for ch in range(3):
        page[...,ch]=page[...,ch]*(1-a)+canvas[...,ch]*a
    return page
L=np.asarray(Image.open('../../v12/02_load_game_v12.png').convert('RGB')).astype(np.float32)
I=np.asarray(Image.open('../../v12/04_identity_v12.png').convert('RGB')).astype(np.float32)
for frac in [0.72]:
  Lc=L.copy(); Ic=I.copy()
  for (cx,cy,k) in [(426,270,'jp'),(428,458,'eu'),(428,640,'cn')]:
    portrait(Lc,cx,cy,56,k,frac,5)
  for (cx,cy,k) in [(382,376,'jp'),(658,376,'eu'),(934,376,'cn')]:
    portrait(Ic,cx,cy,45.5,k,frac,4)
  Image.fromarray(Lc.clip(0,255).astype(np.uint8)).crop((340,190,520,720)).resize((360,1060)).save('proto_load.png')
  Image.fromarray(Ic.clip(0,255).astype(np.uint8)).crop((300,300,1010,460)).resize((1420,320)).save('proto_id.png')

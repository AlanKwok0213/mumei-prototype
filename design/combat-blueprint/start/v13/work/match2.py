import cv2, numpy as np
from PIL import Image
F=0.5
def small(a):
    return cv2.resize(a,None,fx=F,fy=F,interpolation=cv2.INTER_AREA)
pages=['02_load_game_v12.png','04_identity_v12.png','05_appearance_v12.png']
chars={n:np.asarray(Image.open(f'v12/chars/char_uo_{n}.png').convert('RGBA')) for n in ['japanese','european','chinese']}
for pg in pages:
  P=small(cv2.imread('v12/'+pg))
  for n,c in chars.items():
    ch,cw=c.shape[:2]
    best=[]
    for s in np.arange(0.04,0.8,0.005):
      w=int(cw*s*F); h=int(ch*s*F)
      if w<8 or h<8 or w>P.shape[1] or h>P.shape[0]: continue
      t=cv2.resize(c,(w,h),interpolation=cv2.INTER_AREA)
      m=cv2.merge([(t[...,3]>200).astype(np.uint8)*255]*3)
      res=cv2.matchTemplate(P,np.ascontiguousarray(t[...,:3][...,::-1]),cv2.TM_CCOEFF_NORMED,mask=m)
      res=np.nan_to_num(res,nan=0,posinf=0,neginf=0)
      r2=res.copy()
      for _ in range(3):
        _,mx,_,loc=cv2.minMaxLoc(r2)
        if mx<0.8: break
        best.append((round(float(mx),3),round(float(s),3),(int(w/F),int(h/F)),(loc[0]*2,loc[1]*2)))
        x,y=loc; r2[max(0,y-10):y+10,max(0,x-10):x+10]=0
    best.sort(reverse=True)
    print(pg,n,best[:6], flush=True)

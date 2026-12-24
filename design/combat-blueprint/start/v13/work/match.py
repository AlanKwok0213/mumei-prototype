import cv2, numpy as np
from PIL import Image
pages=['02_load_game_v12.png','04_identity_v12.png','05_appearance_v12.png']
chars={n:np.asarray(Image.open(f'v12/chars/char_uo_{n}.png').convert('RGBA')) for n in ['japanese','european','chinese']}
for pg in pages:
  P=cv2.imread('v12/'+pg)
  for n,c in chars.items():
    ch,cw=c.shape[:2]
    best=[]
    for s in np.arange(0.04,0.8,0.01):
      w=int(cw*s); h=int(ch*s)
      if w<20 or h<20 or w>P.shape[1] or h>P.shape[0]: continue
      t=cv2.resize(c,(w,h),interpolation=cv2.INTER_AREA)
      m=cv2.merge([(t[...,3]>200).astype(np.uint8)*255]*3)
      res=cv2.matchTemplate(P,np.ascontiguousarray(t[...,:3][...,::-1]),cv2.TM_CCOEFF_NORMED,mask=m)
      res=np.nan_to_num(res,nan=0,posinf=0,neginf=0)
      _,mx,_,loc=cv2.minMaxLoc(res)
      best.append((float(mx),round(float(s),3),(w,h),loc))
    best.sort(reverse=True)
    print(pg,n,[(round(b[0],3),b[1],b[2],b[3]) for b in best[:3]], flush=True)

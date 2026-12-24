import cv2, numpy as np
from PIL import Image
jp=np.asarray(Image.open('v12/chars/char_uo_japanese.png').convert('RGBA'))
ch,cw=jp.shape[:2]
def search(pg, region, scales, F=1.0):
    P=cv2.imread('v12/'+pg)
    x0,y0,x1,y1=region
    P=P[y0:y1,x0:x1]
    if F!=1.0: P=cv2.resize(P,None,fx=F,fy=F,interpolation=cv2.INTER_AREA)
    out=[]
    for s in scales:
      w=int(cw*s*F); h=int(ch*s*F)
      if w<8 or h<8 or w>P.shape[1] or h>P.shape[0]: continue
      t=cv2.resize(jp,(w,h),interpolation=cv2.INTER_AREA)
      m=cv2.merge([(t[...,3]>200).astype(np.uint8)*255]*3)
      res=cv2.matchTemplate(P,np.ascontiguousarray(t[...,:3][...,::-1]),cv2.TM_CCOEFF_NORMED,mask=m)
      res=np.nan_to_num(res,nan=0,posinf=0,neginf=0)
      _,mx,_,loc=cv2.minMaxLoc(res)
      out.append((round(float(mx),4),round(float(s),3),(int(round(w/F)),int(round(h/F))),(int(round(loc[0]/F))+x0,int(round(loc[1]/F))+y0)))
    out.sort(reverse=True)
    return out[:3]
print('app', search('05_appearance_v12.png',(250,150,750,900), np.arange(0.45,0.7,0.002)))
print('sum', search('04_identity_v12.png',(1350,250,1800,750), np.arange(0.3,0.42,0.002)))
for nm,c in [('jp',(354,190,497,337)),('eu',(354,375,497,522)),('cn',(354,560,497,706))]:
    pass


import numpy as np, cv2
from PIL import Image
B=cv2.cvtColor(np.asarray(Image.open('../../v12/04_identity_v12.png').convert('RGB')),cv2.COLOR_RGB2GRAY)
jp=np.asarray(Image.open('../../v12/chars/char_uo_japanese.png').convert('RGBA'))
reg=B[250:760,1380:1820]
for s in np.arange(0.25,0.5,0.01):
    W=int(round(jp.shape[1]*s)); H=int(round(jp.shape[0]*s))
    if H>reg.shape[0] or W>reg.shape[1]: continue
    t=cv2.resize(jp,(W,H),interpolation=cv2.INTER_AREA)
    g=cv2.cvtColor(t[...,:3],cv2.COLOR_RGB2GRAY)
    m=(t[...,3]>200).astype(np.uint8)*255
    res=cv2.matchTemplate(reg,g,cv2.TM_CCOEFF_NORMED,mask=m)
    res=np.nan_to_num(res,nan=-1,posinf=-1,neginf=-1)
    _,v,_,loc=cv2.minMaxLoc(res)
    print(round(s,2), round(v,3), loc[0]+1380, loc[1]+250, W,H)

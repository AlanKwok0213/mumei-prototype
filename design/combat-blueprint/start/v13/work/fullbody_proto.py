
import numpy as np, cv2
from PIL import Image
def placed_alpha(cut, s, x, y, shape):
    W=int(round(cut.shape[1]*s)); H=int(round(cut.shape[0]*s))
    t=cv2.resize(cut,(W,H),interpolation=cv2.INTER_AREA)
    A=np.zeros(shape[:2],np.float32)
    A[y:y+H,x:x+W]=t[...,3]/255.0
    return A
def paste(page, cut, s, x, y):
    W=int(round(cut.shape[1]*s)); H=int(round(cut.shape[0]*s))
    t=cv2.resize(cut,(W,H),interpolation=cv2.INTER_AREA).astype(np.float32)
    x0=max(x,0); y0=max(y,0); x1=min(x+W,page.shape[1]); y1=min(y+H,page.shape[0])
    tt=t[y0-y:y1-y, x0-x:x1-x]
    a=tt[...,3:]/255.0
    page[y0:y1,x0:x1]=page[y0:y1,x0:x1]*(1-a)+tt[...,:3]*a
    return page
old=np.asarray(Image.open('../../v12/chars/char_uo_japanese.png').convert('RGBA'))
new=np.asarray(Image.open('jp_ab2_cut.png').convert('RGBA'))
def torso(c):
    a=c[...,3]>128; ys,xs=np.where(a); H=c.shape[0]
    b=(ys>0.35*H)&(ys<0.6*H); return np.median(xs[b])
# appearance
P=np.asarray(Image.open('../../v12/05_appearance_v12.png').convert('RGB')).copy()
orig=P.copy()
A=placed_alpha(old,0.581,344,216,P.shape)
m=cv2.dilate((A>0.02).astype(np.uint8),np.ones((5,5),np.uint8))
bg=cv2.inpaint(P,m*255,7,cv2.INPAINT_TELEA)
bg[:263,328:644]=orig[:263,328:644]
oldH=(1100-1)*0.581; oldBot=216+1101*0.581
s=oldH/(1068-1)
y=int(round(oldBot-1069*s))
cx_old=344+torso(old)*0.581
x=int(round(cx_old-torso(new)*s))
print('app', s, x, y, 'oldbot', oldBot)
bgf=bg.astype(np.float32)
paste(bgf,new,s,x,y)
bgf[:263,328:644]=orig[:263,328:644]
out=bgf.clip(0,255).astype(np.uint8)
Image.fromarray(out).save('proto_app_page.png')
Image.fromarray(out).crop((200,180,800,900)).save('proto_app.png')
# identity summary
Q=np.asarray(Image.open('../../v12/04_identity_v12.png').convert('RGB')).copy()
A2=placed_alpha(old,0.36,1476,296,Q.shape)
m2=cv2.dilate((A2>0.02).astype(np.uint8),np.ones((5,5),np.uint8))
bg2=cv2.inpaint(Q,m2*255,7,cv2.INPAINT_TELEA).astype(np.float32)
oldH2=(1100-1)*0.36; oldBot2=296+1101*0.36
s2=oldH2/(1068-1)
y2=int(round(oldBot2-1069*s2))
cx2=1476+torso(old)*0.36
x2=int(round(cx2-torso(new)*s2))
print('sum', s2, x2, y2, 'oldbot', oldBot2)
paste(bg2,new,s2,x2,y2)
out2=bg2.clip(0,255).astype(np.uint8)
Image.fromarray(out2).save('proto_id_page.png')
Image.fromarray(out2).crop((1380,260,1800,760)).save('proto_sum.png')

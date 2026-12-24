
from PIL import Image
import numpy as np, cv2
R='/workspace/mumei-combat-blueprint/start/'
def load(p): return np.asarray(Image.open(p).convert('RGBA')).astype(np.float32)
c=load('comp6_japanese.png'); H,W=c.shape[:2]
v=load(R+'v15/chars/char_v15_japanese.png'); vp=np.zeros_like(c); vp[40:]=v
rgb=c[...,:3]
skin=(rgb[...,0]>140)&(rgb[...,0]>rgb[...,2]+40)&(rgb[...,1]>rgb[...,2]+15)&(c[...,3]>100)
skin[130:]=False
print('skin',skin.sum(), 'bbox', np.where(skin)[1].min(), np.where(skin)[1].max(), np.where(skin)[0].min(), np.where(skin)[0].max())
vis=c.copy(); vis[skin]=[0,255,0,255]
# also mark pixels where comp differs from v15 in head
al=vis[...,3:]/255; t=vis[...,:3]*al+np.array([255,0,255])*(1-al)
im=Image.fromarray(t.clip(0,255).astype(np.uint8)).crop((100,20,330,300)); im=im.resize((im.width*3,im.height*3)); im.save('insp52.png')

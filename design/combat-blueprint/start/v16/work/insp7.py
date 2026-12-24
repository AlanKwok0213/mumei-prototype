
from PIL import Image
import numpy as np, cv2
R='/workspace/mumei-combat-blueprint/start/'
def load(p): return np.asarray(Image.open(p).convert('RGBA')).astype(np.float32)
cells=[]
for k in ['japanese','european','chinese']:
    b=load(R+f'v15/chars/char_v15_{k}.png'); H,W=b.shape[:2]
    wa=np.load(f'wa_{k}.npy'); wmk=np.load(f'mk13_{k}.npy')
    def comp(x,bg):
        al=x[...,3:]/255; return x[...,:3]*al+np.array(bg)*(1-al)
    cb=comp(b,(150,150,150)); ca=comp(wa,(150,150,150))
    bl=0.5*cb+0.5*ca
    h=int(H*0.3)
    im=Image.fromarray(bl[:h].clip(0,255).astype(np.uint8))
    cells.append(im.resize((im.width*2,im.height*2),Image.LANCZOS))
o=Image.new('RGB',(sum(c.width+6 for c in cells),max(c.height for c in cells)),'white'); x=0
for c in cells: o.paste(c,(x,0)); x+=c.width+6
o.save('insp7.png'); print(o.size)

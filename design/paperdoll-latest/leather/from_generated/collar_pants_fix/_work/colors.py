from PIL import Image
import numpy as np
pel=np.array(Image.open('collar_pants_fix/_work/pelvis_poly.png').convert('RGBA'))
orig=np.array(Image.open('parts/leather_trousers_pelvis_briefs.png').convert('RGBA'))
thL=np.array(Image.open('parts/leather_trousers_thigh_imgL.png').convert('RGBA'))
thR=np.array(Image.open('parts/leather_trousers_thigh_imgR.png').convert('RGBA'))
src=np.array(Image.open('collar_fix/_work/src_on_jerkin.png').convert('RGB'))
for y in range(300,412,8):
    def med(a, x0,x1):
        sl=a[y,x0:x1]
        if sl.shape[-1]==4:
            m=sl[:,3]>40
            if m.sum()<3: return None
            return tuple(int(v) for v in np.median(sl[m,:3],axis=0))
        return tuple(int(v) for v in np.median(sl,axis=0))
    print(y, 'poly', med(pel,380,430), 'orig', med(orig,380,430), 'thL', med(thL,340,380), 'thR', med(thR,410,450), 'src', med(src,390,430))

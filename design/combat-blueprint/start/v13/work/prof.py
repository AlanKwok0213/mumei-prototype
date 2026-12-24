
import numpy as np, cv2
from PIL import Image
def prof(pg,cx,cy,R):
    im=np.asarray(Image.open('../../v12/'+pg+'.png').convert('RGB')).astype(int)
    out=[]
    for r in range(R-20,R+12):
        pts=[]
        for ang in np.linspace(0,2*np.pi,180,endpoint=False):
            x=int(round(cx+r*np.cos(ang))); y=int(round(cy+r*np.sin(ang)))
            pts.append(im[y,x])
        pts=np.array(pts)
        lum=pts.mean(1)
        out.append((r, tuple(np.median(pts,0).astype(int)), int(np.percentile(lum,25)), int(np.percentile(lum,75))))
    print(pg,cx,cy)
    for o in out: print(' ',o)
prof('02_load_game_v12',426,270,62)
prof('02_load_game_v12',428,458,62)
prof('04_identity_v12',382,376,52)
prof('04_identity_v12',658,376,52)

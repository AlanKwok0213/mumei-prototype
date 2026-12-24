
import numpy as np, cv2
from PIL import Image
for pg,box in [('02_load_game_v12',(300,150,600,750)),('04_identity_v12',(280,250,1040,500))]:
    im=np.asarray(Image.open('../../v12/'+pg+'.png').convert('RGB'))
    x0,y0,x1,y1=box
    g=cv2.cvtColor(im[y0:y1,x0:x1],cv2.COLOR_RGB2GRAY)
    g=cv2.medianBlur(g,3)
    c=cv2.HoughCircles(g,cv2.HOUGH_GRADIENT,1,150,param1=100,param2=40,minRadius=40,maxRadius=90)
    cs=sorted([(int(a+x0),int(b+y0),int(r)) for a,b,r in np.round(c[0])]) if c is not None else []
    print(pg,cs)
    for (cx,cy,r) in cs:
        # sample ring colors
        for rr in [r-8,r-3,r,r+3,r+6]:
            cols=[im[cy,cx+rr],im[cy,cx-rr],im[cy+rr,cx],im[cy-rr,cx]]
            print('  r',rr,[tuple(int(v) for v in k) for k in cols])

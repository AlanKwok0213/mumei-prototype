import sys; sys.path.insert(0,'.')
import recruit as R
from PIL import ImageDraw
orig=ImageDraw.ImageDraw.line
def line(self, xy, *a, **k):
    pts=list(xy)
    if len(pts)>3:
        print('polyline', len(pts), pts[0], pts[-1], k.get('fill'))
    return orig(self, xy, *a, **k)
ImageDraw.ImageDraw.line=line
im=R.hall(floor_y=900)
R.recruit(im,1500,752,530,'bow','hood',(120,100,72))
im.resize((1920,1080)).save('dbg.png')

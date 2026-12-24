
from PIL import Image, ImageDraw
import numpy as np, cv2
def comp(a,bg):
    a=a.astype(float); al=a[...,3:4]/255
    return (a[...,:3]*al+np.array(bg)*(1-al)).astype(np.uint8)
L=lambda p: np.asarray(Image.open(p).convert('RGBA'))
T=128
tiles=[]
for k in ['chinese','european','japanese']:
    b=L(f'comp17d2_{k}.png')
    fg=(b[...,3]>10).astype(np.uint8)
    cnts,_=cv2.findContours(fg,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
    pts=np.concatenate([c[:,0] for c in cnts])
    # sample contour points spaced
    sel=pts[::max(1,len(pts)//14)]
    for (x,y) in sel:
        x0=int(np.clip(x-T//4,0,b.shape[1]-T//2)); y0=int(np.clip(y-T//4,0,b.shape[0]-T//2))
        cr=b[y0:y0+T//2, x0:x0+T//2]
        t=np.concatenate([comp(cr,(235,235,225)),comp(cr,(20,20,25))],1)
        t=np.repeat(np.repeat(t,2,0),2,1)
        tiles.append(t)
n=len(tiles); cols=6
rows=(n+cols-1)//cols
th,tw=tiles[0].shape[:2]
sheet=np.full((rows*(th+4),cols*(tw+4),3),128,np.uint8)
for i,t in enumerate(tiles):
    r,c=divmod(i,cols); sheet[r*(th+4):r*(th+4)+th, c*(tw+4):c*(tw+4)+tw]=t
Image.fromarray(sheet).save('insp121.png'); print(sheet.shape, n)

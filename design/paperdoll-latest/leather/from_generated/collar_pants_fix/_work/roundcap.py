
import numpy as np
from PIL import Image, ImageDraw
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
def comp(im):
    bg=np.full(im.shape[:2]+(3,),235,np.uint8)
    al=im[...,3:4].astype(np.float32)/255
    return (im[...,:3].astype(np.float32)*al+bg*(1-al)).astype(np.uint8)
v6=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_collar_v6try.png').convert('RGBA'))
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB'))

def rounded(cut_left, radius_extra=0):
    m=v6.copy()
    # clear pointed tip
    for y in range(150,155):
        for x in range(320, 324+cut_left):
            if x < 324+cut_left:
                m[y,x,3]=0
    # draw rounded cap at new end using high-res ellipse
    scale=8
    cap=Image.new('L',(768*scale,768*scale),0)
    d=ImageDraw.Draw(cap)
    # end around x=324+cut_left
    left=324+cut_left
    # ellipse centered near end
    d.ellipse(((left-1)*scale, 149*scale, (left+5)*scale, 155*scale), fill=255)
    cm=np.array(cap.resize((768,768), Image.BOX))
    yy,xx=np.mgrid[0:768,0:768]
    use=(cm>20)&(xx<=left+4)&(yy>=149)&(yy<=155)
    # don't overwrite far interior unnecessarily, but ok if collar
    add=use & (m[...,3]<cm)
    m[add,:3]=(70,50,36)
    m[add,3]=np.maximum(m[add,3], cm[add])
    return m

cands=[]
for cut in (0,1,2):
    cands.append((cut, rounded(cut)))
box=(314,142,348,164)
x0,y0,x1,y1=box
parts=[src[y0:y1,x0:x1], comp(v6)[y0:y1,x0:x1]]+[comp(im)[y0:y1,x0:x1] for _,im in cands]
gap=np.full((y1-y0,2,3),80,np.uint8)
row=parts[0]
for im in parts[1:]:
    row=np.concatenate([row,gap,im],axis=1)
Image.fromarray(row).resize((row.shape[1]*7,row.shape[0]*7), Image.NEAREST).save(base+'collar_pants_fix/_work/view/roundcap.png')
for cut,im in cands:
    Image.fromarray(im).save(base+f'collar_pants_fix/_work/roundcap_{cut}.png')

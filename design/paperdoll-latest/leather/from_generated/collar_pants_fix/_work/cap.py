
import numpy as np
from PIL import Image, ImageDraw
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
v6=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_collar_v6try.png').convert('RGBA'))

def comp(im):
    bg=np.full(im.shape[:2]+(3,),235,np.uint8)
    al=im[...,3:4].astype(np.float32)/255
    return (im[...,:3].astype(np.float32)*al+bg*(1-al)).astype(np.uint8)

# M: rounded cap drawn as ellipse over the tip, using leather color, clipped to stay near collar
m=v6.copy()
# remove pointed tip pixels
for y,x in [(152,323),(153,323)]:
    m[y,x,3]=0
# draw rounded end
cap=Image.new('L',(768,768),0)
d=ImageDraw.Draw(cap)
# ellipse covering end, rounded
d.ellipse((323,149,330,155), fill=255)
cm=np.array(cap)>0
# only add where currently transparent and within end region
add=cm & (m[...,3]==0)
# don't fill the skin gap too far right
yy,xx=np.mgrid[0:768,0:768]
add &= (xx<=327) & (yy<=155) & (yy>=150)
m[add,:3]=(72,52,38)
m[add,3]=255
# restore collar pixels that were removed if ellipse covers them
# color the cap with nearby leather
for y,x in zip(*np.where(add)):
    m[y,x,:3]=v6[min(y,153), min(max(x,324),327), :3] if v6[min(y,153), min(max(x,324),327),3]>0 else (72,52,38)

# N: rounded end that follows source curve more, ellipse shifted
n=v6.copy()
cap=Image.new('L',(768,768),0)
d=ImageDraw.Draw(cap)
d.ellipse((322,150,329,156), fill=255)
cm=np.array(cap)>0
add=cm & (n[...,3]==0) & (xx<=326) & (yy>=151) & (yy<=155)
n[add,:3]=(70,50,36)
n[add,3]=255

# O: keep tip, add rounded lower outer edge along source shoulder curve but only collar-like short curve
o=v6.copy()
# rounded outer edge: pixels along a curve from tip down to shoulder
curve=[(153,323),(154,324),(154,325),(155,326),(155,327),(156,328),(156,329)]
for y,x in curve:
    if o[y,x,3]==0:
        o[y,x,:3]=(68,48,34)
        o[y,x,3]=255

src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB'))
box=(316,142,348,164)
x0,y0,x1,y1=box
parts=[src[y0:y1,x0:x1], comp(v6)[y0:y1,x0:x1], comp(m)[y0:y1,x0:x1], comp(n)[y0:y1,x0:x1], comp(o)[y0:y1,x0:x1]]
gap=np.full((y1-y0,2,3),140,np.uint8)
row=parts[0]
for p in parts[1:]:
    row=np.concatenate([row,gap,p],axis=1)
Image.fromarray(row).resize((row.shape[1]*8,row.shape[0]*8), Image.NEAREST).save(base+'collar_pants_fix/_work/view/cap.png')
for name,im in [('M',m),('N',n),('O',o)]:
    Image.fromarray(im).save(base+f'collar_pants_fix/_work/cap_{name}.png')

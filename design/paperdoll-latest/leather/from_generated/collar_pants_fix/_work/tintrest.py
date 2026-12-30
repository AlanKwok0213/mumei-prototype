from PIL import Image
import numpy as np

def tint(im, color):
    a=np.array(im.convert('RGBA'))
    m=a[...,3]>20
    for c in range(3):
        a[...,c][m]=(a[...,c][m]*0.35 + color[c]*0.65).astype(np.uint8)
    return Image.fromarray(a)

canvas=Image.new('RGBA',(768,768),(230,230,230,255))
canvas=Image.alpha_composite(canvas, tint(Image.open('parts/leather_trousers_thigh_imgR.png'), (40,60,220)))
canvas=Image.alpha_composite(canvas, tint(Image.open('collar_pants_fix/_work/pelvis_poly.png'), (220,30,30)))
canvas=Image.alpha_composite(canvas, tint(Image.open('parts/leather_trousers_thigh_imgL.png'), (30,180,40)))
canvas.convert('RGB').crop((300,270,490,540)).resize((380,540), Image.Resampling.NEAREST).save('collar_pants_fix/_work/tint_rest.png')

# thigh alpha edges
for n,p in [('L','parts/leather_trousers_thigh_imgL.png'),('R','parts/leather_trousers_thigh_imgR.png'),('P','collar_pants_fix/_work/pelvis_poly.png')]:
    a=np.array(Image.open(p).convert('RGBA'))
    print('==',n)
    for y in range(300,430,6):
        xs=np.where(a[y,:,3]>20)[0]
        if len(xs):
            print(y,int(xs.min()),int(xs.max()))

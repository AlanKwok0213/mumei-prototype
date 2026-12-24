from PIL import Image
import numpy as np
from scipy import ndimage
l=np.array(Image.open('logo_cut.png').convert('RGBA')).astype(int)
R,G,B,A=l[...,0],l[...,1],l[...,2],l[...,3]
gold=(R>110)&(G>75)&(R-B>40)
sub=gold[0:125,730:920]
cl=ndimage.binary_closing(sub,iterations=2)
lab,n=ndimage.label(cl)
sizes=ndimage.sum(sub,lab,range(1,n+1))
keep=lab==np.argmax(sizes)+1
keep=ndimage.binary_fill_holes(keep)  # include holes? no, holes are interiors
# ring region: component including its interior holes
comp=np.zeros(l.shape[:2],bool); comp[0:125,730:920]=keep
dist=ndimage.distance_transform_edt(~comp)
region=dist<=3.5
region[118:,:]=False
region[:, :732]=False; region[:,915:]=False
silver=(np.abs(R-G)<22)&(np.abs(G-B)<22)&(np.maximum(np.maximum(R,G),B)>140)
black=(np.maximum(np.maximum(R,G),B)<70)
# pixels that belong to letters: silver connected to letter silver outside region, or black letter body
# simpler: remove silver pixels whose neighbourhood is mostly silver/black letter and not gold
dgold=ndimage.distance_transform_edt(~gold)
bad = region & (dgold>4) & (silver | black | ((B>R+10)))
m = region & ~bad & (A>20)
m = ndimage.binary_opening(m, iterations=1)
lab2,n2=ndimage.label(m); s2=ndimage.sum(m,lab2,range(1,n2+1)); m=lab2==np.argmax(s2)+1
alpha=np.where(m, A, 0).astype(np.uint8)
# soften edge
out=l.copy(); out[...,3]=alpha
img=Image.fromarray(out.astype(np.uint8)).crop((730,0,920,122))
img.save('v8_rings_c.png')
bg=Image.new('RGBA',img.size,(200,30,30,255)); bg.alpha_composite(img)
bg2=Image.new('RGBA',img.size,(232,216,182,255)); bg2.alpha_composite(img)
c=Image.new('RGB',(img.width*4+10,img.height*4),(255,255,255))
c.paste(bg.convert('RGB').resize((img.width*4,img.height*4),Image.LANCZOS),(0,0))
c.save('/tmp/rings_c.png')
print(img.size)

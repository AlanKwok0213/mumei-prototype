
from PIL import Image
im=Image.open('insp75.png')
W,H=im.size
rh=H//3
# each row has 4 tiles
for i,k in enumerate(['jp','eu','cn']):
    row=im.crop((0,i*rh,W,(i+1)*rh))
    row.save(f'insp78_{k}.png')
print(W,rh)

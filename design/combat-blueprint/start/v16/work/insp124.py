
from PIL import Image
import numpy as np
R='/workspace/mumei-combat-blueprint/start'
def L(p): return np.asarray(Image.open(p).convert('RGB'))
# load portraits
rows=[]
for v in ['v15','v16']:
    im=L(f'{R}/{v}/02_load_game_{v}.png')
    crops=[im[cy-75:cy+75, cx-75:cx+75] for cx,cy in [(426,270),(428,458),(428,640)]]
    rows.append(np.concatenate(crops,1))
rows=[np.repeat(np.repeat(r,2,0),2,1) for r in rows]
Image.fromarray(np.concatenate(rows,0)).save('insp124_load.png')
# identity summary
rows=[]
for v in ['v15','v16']:
    im=L(f'{R}/{v}/04_identity_{v}.png')
    rows.append(im[150:720,1380:1820])
Image.fromarray(np.concatenate(rows,1)).save('insp124_id.png')
# identity cards
rows=[]
for v in ['v15','v16']:
    im=L(f'{R}/{v}/04_identity_{v}.png')
    rows.append(im[290:460,300:1140])
Image.fromarray(np.concatenate(rows,0)).save('insp124_cards.png')
# appearance preview
rows=[]
for v in ['v15','v16']:
    im=L(f'{R}/{v}/05_appearance_{v}.png')
    rows.append(im[150:900,300:680])
Image.fromarray(np.concatenate(rows,1)).save('insp124_app.png')

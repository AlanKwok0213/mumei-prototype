
import os
os.chdir('/workspace/paperdoll_1228/leather_parts_1230/from_generated')
from PIL import Image, ImageDraw
import numpy as np
# save full frames and find dark boot? just make contact of lower body bigger
for i in (0,4,8,12):
    im=Image.open(f'frames/frame_{i:02d}.png').convert('RGB')
    im.crop((240,400,560,760)).resize((640,720), Image.LANCZOS).save(f'collar_pants_fix/_work/view/leg_{i:02d}.png')


import numpy as np, cv2
from PIL import Image
src=np.array(Image.open('/cursor/stores/user/grok-bot/agents/fcf69608-6632-4a56-9c5a-750a231d3dea/assets/91f3833a490aa00c2dbc0e5136c541e7277005eef9ea19faf0f0464d20d9b592.jpg').convert('RGB'))
bg=np.array([244,244,244])
dist=np.linalg.norm(src.astype(float)-bg, axis=2)
fg=dist>18
print('fg', fg.sum())
# jerkin crop compare
crop=src[140:460,430:700]
Image.fromarray(crop).save('/workspace/paperdoll_1228/leather_parts_1230/from_generated/_work/src_jerk_crop.png')
fgc=(fg[140:460,430:700]*255).astype(np.uint8)
Image.fromarray(fgc).save('/workspace/paperdoll_1228/leather_parts_1230/from_generated/_work/fg_jerk.png')

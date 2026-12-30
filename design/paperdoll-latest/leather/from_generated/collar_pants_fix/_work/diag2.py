
import os, sys, traceback
os.chdir('/workspace/paperdoll_1228/leather_parts_1230/from_generated')
sys.path.insert(0,'_work')
import assemble as A
import numpy as np
from PIL import Image, ImageDraw
log=open('collar_pants_fix/_work/view/diag2.txt','w')
try:
    P,L=A.load()
    def alpha(im):
        return np.array(im.convert('RGBA'))[...,3]
    # rest pose? find rest index or use part canvases directly
    for name in ['leather_trousers_pelvis_briefs','leather_trousers_thigh_imgL','leather_trousers_thigh_imgR','leather_trousers_shin_imgL','leather_trousers_shin_imgR']:
        a=np.array(Image.open(f'parts/{name}.png').convert('RGBA'))
        ys,xs=np.where(a[...,3]>20)
        log.write(f'{name} bbox x {xs.min()}-{xs.max()} y {ys.min()}-{ys.max()}\n')
    briefs=np.array(Image.open('/workspace/paperdoll_1228/self_rig_inplace_run/v23/parts/briefs.png').convert('RGBA'))
    ys,xs=np.where(briefs[...,3]>20)
    log.write(f'briefs bbox x {xs.min()}-{xs.max()} y {ys.min()}-{ys.max()}\n')

    # For each frame, posed layers alpha
    for i in range(16):
        body=dict(A.rig.posed(P,i))
        le=A.posed_leather(P,L,i)
        pel=alpha(le['lpel'])>20
        thL=alpha(le['lthL'])>20
        thR=alpha(le['lthR'])>20
        shL=alpha(le['lshL'])>20
        shR=alpha(le['lshR'])>20
        br=alpha(body['briefs'])>20
        jer=alpha(le['ljer'])>20
        # briefs visible: briefs not covered by any leather above it
        # above briefs: lpel, torso, ljer, neck, head, shL, lshL, foL, lfoL, thL, lthL, uaL, faL, lbrL, haL
        cover = pel|thL|shL|jer
        # also arms? ignore
        vis_br = br & ~cover
        log.write(f'f{i:02d} briefs_visible {int(vis_br.sum())} pel {int(pel.sum())} thL {int(thL.sum())} thR {int(thR.sum())}\n')

    # rest canvases overlap
    pel=np.array(Image.open('parts/leather_trousers_pelvis_briefs.png').convert('RGBA'))
    thL=np.array(Image.open('parts/leather_trousers_thigh_imgL.png').convert('RGBA'))
    thR=np.array(Image.open('parts/leather_trousers_thigh_imgR.png').convert('RGBA'))
    log.write('rest parts are in rest canvas\n')
    # pelvis bottom profile
    pa=pel[...,3]>20
    for y in range(290,385,4):
        xs=np.where(pa[y])[0]
        if len(xs):
            log.write(f'pel y{y} x {xs.min()}-{xs.max()} n {len(xs)}\n')
    for name,arr in [('thL',thL),('thR',thR)]:
        a=arr[...,3]>20
        for y in range(310,530,10):
            xs=np.where(a[y])[0]
            if len(xs):
                log.write(f'{name} y{y} x {xs.min()}-{xs.max()}\n')
    log.write('done\n')
except Exception:
    log.write(traceback.format_exc())
log.close()

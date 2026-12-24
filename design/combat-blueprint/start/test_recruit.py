import sys; sys.path.insert(0,'.')
from recruit import *
im=hall(floor_y=880)
for i,(wp,hd,tu) in enumerate([('sword','kettle',(112,92,66)),('spear','cap',(96,100,78)),('bow','hood',(120,100,72))]):
    recruit(im, 400+560*i, 860, 600, wp, hd, tu)
im.resize((1920,1080)).save('test_recruit.png')

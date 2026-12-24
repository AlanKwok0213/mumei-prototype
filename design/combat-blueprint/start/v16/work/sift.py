
from PIL import Image
import numpy as np, cv2
R='/workspace/mumei-combat-blueprint/start/'
def load(v,k):
    x=np.asarray(Image.open(R+f'{v}/chars/char_{v}_{k}.png').convert('RGBA')).astype(np.float32)
    al=x[...,3:]/255; return (x[...,:3]*al+np.array([150,150,150])*(1-al)).astype(np.uint8), x
sift=cv2.SIFT_create(nfeatures=8000)
for k in ['japanese','european','chinese']:
    ga,_=load('v13',k); gb,b=load('v15',k)
    H=b.shape[0]
    ka,da=sift.detectAndCompute(cv2.cvtColor(ga,cv2.COLOR_RGB2GRAY),None)
    mb=np.zeros(gb.shape[:2],np.uint8); mb[int(0.16*H):int(0.62*H)]=255
    kb,db=sift.detectAndCompute(cv2.cvtColor(gb,cv2.COLOR_RGB2GRAY),mb)
    bf=cv2.BFMatcher()
    ms=bf.knnMatch(da,db,k=2)
    good=[m for m,n in ms if m.distance<0.72*n.distance]
    src=np.float32([ka[m.queryIdx].pt for m in good]); dst=np.float32([kb[m.trainIdx].pt for m in good])
    M,inl=cv2.estimateAffinePartial2D(src,dst,ransacReprojThreshold=3)
    print(k,len(good),int(inl.sum()),np.round(M,4).tolist())
    np.save(f'sift_{k}.npy',M)
    # also full affine
    M2,inl2=cv2.estimateAffine2D(src,dst,ransacReprojThreshold=3)
    print('  aff',int(inl2.sum()),np.round(M2,4).tolist())

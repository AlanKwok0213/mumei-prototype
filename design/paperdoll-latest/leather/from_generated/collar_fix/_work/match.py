import numpy as np, cv2
from PIL import Image
src=np.array(Image.open('_work/source.jpg').convert('RGB'))
j=np.array(Image.open('parts/leather_jerkin_torso.png').convert('RGBA'))
# features
sg=cv2.cvtColor(src,cv2.COLOR_RGB2GRAY)
jg=cv2.cvtColor(j[...,:3],cv2.COLOR_RGB2GRAY)
mask=(j[...,3]>200).astype(np.uint8)*255
orb=cv2.ORB_create(4000)
k1,d1=orb.detectAndCompute(sg,None)
k2,d2=orb.detectAndCompute(jg,mask)
bf=cv2.BFMatcher(cv2.NORM_HAMMING)
m=bf.knnMatch(d1,d2,k=2)
good=[a for a,b in m if a.distance<0.75*b.distance]
print('good',len(good))
p1=np.float32([k1[a.queryIdx].pt for a in good])
p2=np.float32([k2[a.trainIdx].pt for a in good])
M,inl=cv2.estimateAffinePartial2D(p1,p2,method=cv2.RANSAC,ransacReprojThreshold=2.0)
print(M,'inliers',int(inl.sum()) if inl is not None else None)
np.save('collar_fix/_work/src_to_jerkin.npy',M)
# warp source to jerkin canvas
w=cv2.warpAffine(src,M,(768,768),flags=cv2.INTER_LINEAR,borderValue=(242,242,242))
Image.fromarray(w).save('collar_fix/_work/src_on_jerkin.png')
# blend
jj=j[...,:3].astype(int); al=j[...,3:4]/255
comp=(jj*al + w*(1-al)).astype(np.uint8)
bl=((comp.astype(int)+w.astype(int))//2).astype(np.uint8)
Image.fromarray(bl).crop((300,110,470,330)).resize((510,660),Image.LANCZOS).save('collar_fix/_work/blend_jerkin_src.png')

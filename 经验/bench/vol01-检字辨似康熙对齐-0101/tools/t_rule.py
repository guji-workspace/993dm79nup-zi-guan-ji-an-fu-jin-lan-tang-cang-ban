import sys,numpy as np,cv2; sys.path.insert(0,'/home/user/zgseg')
from common import *; from common import _groups
for p in map(int,sys.argv[1:]):
    im,g=load(p); b,_=binarize(g); top,bot,_,_,_=block(b)
    v=cv2.morphologyEx(b,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_RECT,(1,90)))
    cov=(v[top:bot]>0).sum(0)/(bot-top)
    cov=np.convolve(cov,np.ones(7),'same')  # tolerate slight slant
    xs=np.where(cov>0.30)[0]
    print(p,[(a,c,round(float(cov[a:c+1].max()),2)) for a,c in _groups(xs,10)])

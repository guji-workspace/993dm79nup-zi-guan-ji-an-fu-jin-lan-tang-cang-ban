import sys,numpy as np,cv2
sys.path.insert(0,'/home/user/zgseg'); from common import *
for p in map(int,sys.argv[1:]):
    im,g=load(p); b,_=binarize(g); top,bot,vl,_,_=block(b); print(p,b.shape[1],top,bot,vl)

import sys,numpy as np,cv2
sys.path.insert(0,'/home/user/zgseg'); from common import *
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
ps=list(map(int,sys.argv[1:]))
fig,ax=plt.subplots(len(ps),1,figsize=(16,3*len(ps)))
for a,p in zip(ax,ps):
    im,g=load(p); b,_=binarize(g); top,bot,vl,hk,vk=block(b)
    prof=(b[top+20:bot-20]>0).sum(0)
    a.plot(prof); a.set_title(f'p{p}'); a.set_xlim(0,b.shape[1])
plt.tight_layout(); plt.savefig('/home/user/zgwork/colprof.png',dpi=60)

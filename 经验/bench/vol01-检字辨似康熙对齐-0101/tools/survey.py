import sys,json,numpy as np,cv2
sys.path.insert(0,'/home/user/zgseg'); from common import *
out=[]
for p in range(int(sys.argv[1]),int(sys.argv[2])+1):
    im,g=load(p); b,_=binarize(g); H,W=b.shape
    hk,vk=frame(b)
    rows=np.where(hk.sum(1)>255*W*0.25)[0]; cols=np.where(vk.sum(0)>255*H*0.2)[0]
    # block: top/bottom = outermost long horiz lines in middle band
    top=rows[rows<H*0.35].max() if (rows<H*0.35).any() else -1
    bot=rows[rows>H*0.65].min() if (rows>H*0.65).any() else -1
    # vertical lines groups
    grp=[]
    for c in cols:
        if grp and c-grp[-1][-1]<=3: grp[-1].append(c)
        else: grp.append([c])
    vl=[(g_[0],g_[-1]) for g_ in grp]
    out.append(dict(p=p,W=W,H=H,top=int(top),bot=int(bot),vlines=[(int(a),int(c)) for a,c in vl]))
    print(p,W,H,top,bot,vl)

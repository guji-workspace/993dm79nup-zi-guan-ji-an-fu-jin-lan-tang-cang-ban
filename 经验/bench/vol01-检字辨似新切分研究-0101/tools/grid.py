import numpy as np, cv2
from scipy.ndimage import uniform_filter1d
from common import load, binarize, block, _groups
from cols import rule_mask

def vlines(b,top,bot):
    v=cv2.morphologyEx(b,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_RECT,(1,90)))
    cov=(v[top:bot]>0).sum(0)/(bot-top); cov=np.convolve(cov,np.ones(7),'same')
    return cov

def page_columns(p, ncols, pitch0):
    im,g=load(p); b,n=binarize(g); H,W=b.shape
    top,bot,_,_,_=block(b)
    cov=vlines(b,top,bot)
    v,h=rule_mask(b,top,bot)
    clean=cv2.subtract(b,cv2.dilate(v,np.ones((1,5),np.uint8)))
    clean=cv2.subtract(clean,cv2.dilate(h,np.ones((5,1),np.uint8)))
    nl,lab,st,_=cv2.connectedComponentsWithStats(clean,8)
    clean[np.isin(lab,np.where(st[:,4]<25)[0])]=0
    prof=uniform_filter1d((clean[top+15:bot-15]>0).sum(0).astype(float),21)
    even=(p%2==0)
    grp=_groups(np.where(cov>0.6)[0],10)
    mid=np.median(prof[int(W*0.35):int(W*0.65)])
    filled=np.where(prof>0.25*mid)[0]
    if even:
        E=filled.max() if len(filled) else int(W*0.95)
        cand=[g_ for g_ in grp if g_[1]>=E-15]
        A=min(cand,key=lambda t:t[0])[0] if cand else E+5
        sign=-1
    else:
        E=filled.min() if len(filled) else int(W*0.05)
        cand=[g_ for g_ in grp if g_[0]<=E+15]
        A=max(cand,key=lambda t:t[1])[1] if cand else E-5
        sign=1
    tgt=A+sign*ncols*pitch0; rng=int(0.05*ncols*pitch0)
    xs=np.arange(max(0,tgt-rng),min(W-1,tgt+rng))
    sc=cov[xs]-0.5*np.abs(xs-tgt)/rng
    B=int(xs[np.argmax(sc)]) if cov[xs].max()>0.25 else int(tgt)
    pitch=abs(B-A)/ncols
    gut=[A+sign*k*pitch for k in range(ncols+1)]
    r=int(0.12*pitch)
    for k in range(1,ncols):
        x=int(gut[k]); gut[k]=x-r+int(np.argmin(prof[x-r:x+r]))
    gut=[int(x) for x in gut]
    cols=[(min(gut[k],gut[k+1]),max(gut[k],gut[k+1])) for k in range(ncols)]
    if even: pass   # built right->left already
    else: cols=cols[::-1]
    # reading order right-to-left
    cols=sorted(cols,key=lambda t:-t[0])
    return dict(im=im,b=b,clean=clean,top=top,bot=bot,pitch=pitch,cols=cols,A=A,B=B)

import numpy as np, cv2
from scipy.ndimage import uniform_filter1d
from scipy.signal import find_peaks
def rule_mask(b, top, bot):
    """thin long vertical / horizontal rules (界栏、版框) -> mask"""
    H,W=b.shape
    v=cv2.morphologyEx(b,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_RECT,(1,260)))
    v=cv2.morphologyEx(v,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_RECT,(1,120)))
    h=cv2.morphologyEx(b,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_RECT,(400,1)))
    return v,h
def columns(b, top, bot, pitch_range=(150,330)):
    H,W=b.shape
    v,h=rule_mask(b,top,bot)
    clean=cv2.subtract(b,cv2.dilate(v,np.ones((1,5),np.uint8)))
    clean=cv2.subtract(clean,cv2.dilate(h,np.ones((5,1),np.uint8)))
    band=clean[top+15:bot-15]>0
    prof=band.sum(0).astype(float)
    # rule lines positions (long vertical, coverage > 35% of block height)
    vc=(v[top:bot]>0).sum(0)/(bot-top)
    rl=np.where(vc>0.35)[0]
    rules=[]
    for x in rl:
        if rules and x-rules[-1][1]<=6: rules[-1][1]=x
        else: rules.append([x,x])
    sm=uniform_filter1d(prof,25)
    # pitch by autocorrelation
    s=sm-sm.mean(); ac=np.correlate(s,s,'full')[len(s)-1:]
    lo,hi=pitch_range; pitch=lo+int(np.argmax(ac[lo:hi]))
    # gutters: minima of smoothed profile
    pk,_=find_peaks(-sm,distance=int(pitch*0.6),prominence=sm.max()*0.08)
    return clean,prof,sm,pitch,pk,[tuple(r) for r in rules]

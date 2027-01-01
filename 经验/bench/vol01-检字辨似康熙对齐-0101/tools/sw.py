import numpy as np, cv2
from skimage.morphology import skeletonize
def stroke_width(bin_sub, q=None):
    m=bin_sub>0
    if m.sum()<30: return 0.0
    sk=skeletonize(m).sum()
    return float(m.sum()/max(sk,1))

def runlen(bin_sub, q=60):
    m=(bin_sub>0).astype(np.int8)
    if m.sum()<30: return 0.0
    d=np.diff(np.pad(m,((0,0),(1,1))),axis=1)
    rl=[]
    for r in range(m.shape[0]):
        s=np.where(d[r]==1)[0]; e=np.where(d[r]==-1)[0]
        rl.extend((e-s).tolist())
    rl=np.array(rl); rl=rl[(rl>=2)&(rl<40)]
    return float(np.percentile(rl,q)) if len(rl) else 0.0
def vrunlen(bin_sub,q=60):  # horizontal strokes thickness
    return runlen(bin_sub.T,q)

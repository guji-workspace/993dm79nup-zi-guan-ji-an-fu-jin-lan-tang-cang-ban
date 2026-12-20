import sys, json, numpy as np, cv2
from open_guji_cv.impl.free.free_blocks import ink_mask
PR='/home/user/zg-sandbox/products'; DF='/home/user/993dm79nup-zi-guan-ji-an-fu-jin-lan-tang-cang-ban/data_full'
for a in sys.argv[1:]:
    v,p=a.split(':'); p=int(p)
    lb=json.load(open(f'{PR}/vol{v}/block_detect/p{p:04d}.json'))['layout_blocks']
    W=lb['width']; b=lb['blocks'][0]['box']   # TR coords
    x0,x1=W-1-b[2],W-1-b[0]; y0,y1=int(b[1]),int(b[3])
    g=cv2.imread(f'{DF}/{v}/{p}.png',0)[y0:y1,int(x0):int(x1)]
    ink=ink_mask(g,51,0.72); prof=ink.mean(0)
    s=np.convolve(prof,np.ones(15)/15,'same')
    # gaps: local minima under threshold
    thr=0.25*s.max(); gaps=[]; inside=False
    for i,val in enumerate(s<thr):
        if val and not inside: st=i; inside=True
        if not val and inside: gaps.append((st+i)//2); inside=False
    widths=np.diff(gaps)
    print(a, 'blockW',int(x1-x0),'ncols',len(gaps)-1,'pitch_med',int(np.median(widths)) if len(widths) else None)

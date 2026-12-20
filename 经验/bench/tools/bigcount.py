import sys, json, numpy as np, cv2
from open_guji_cv.impl.free.free_blocks import ink_mask, drop_specks
PR='/home/user/zg-sandbox/products'; DF='/home/user/993dm79nup-zi-guan-ji-an-fu-jin-lan-tang-cang-ban/data_full'
def count(v,p):
    lb=json.load(open(f'{PR}/vol{v}/block_detect/p{p:04d}.json'))['layout_blocks']
    W=lb['width']; b=lb['blocks'][0]['box']; x0,x1=int(W-1-b[2])+15,int(W-1-b[0])-15; y0,y1=int(b[1])+15,int(b[3])-15
    g=cv2.imread(f'{DF}/{v}/{p}.png',0)[y0:y1,x0:x1]
    ink=drop_specks(ink_mask(g,51,0.72),15).astype(np.uint8)
    d=cv2.distanceTransform(ink,cv2.DIST_L2,5)
    th=(d>=7).astype(np.uint8)
    th=cv2.dilate(th,np.ones((61,61),np.uint8))
    n,lab,st,_=cv2.connectedComponentsWithStats(th,8)
    return int((d>=7).sum()), sum(1 for i in range(1,n) if st[i][4]>8000)
for a in sys.argv[1:]:
    v,p=a.split(':'); print(a,count(v,int(p)),flush=True)

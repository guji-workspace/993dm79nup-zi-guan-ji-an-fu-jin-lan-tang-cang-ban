import sys,cv2; sys.path.insert(0,'/home/user/zgseg'); from grid import *
for p in map(int,sys.argv[1:]):
    n,pt=(10,194) if p<=115 else (8,242)
    d=page_columns(p,n,pt); print(p,round(d['pitch'],1),d['A'],d['B'],d['cols'])
    vis=d['im'].copy()
    for a,c in d['cols']: cv2.rectangle(vis,(a,d['top']),(c,d['bot']),(0,0,255),6)
    cv2.imwrite(f'/home/user/zgwork/cols_{p}.jpg',cv2.resize(vis,None,fx=0.25,fy=0.25))

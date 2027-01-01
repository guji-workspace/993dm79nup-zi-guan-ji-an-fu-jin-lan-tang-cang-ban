import sys,numpy as np,cv2
sys.path.insert(0,'/home/user/zgseg'); from common import *; from cols import *
for p in map(int,sys.argv[1:]):
    im,g=load(p); b,_=binarize(g); top,bot,_,_,_=block(b)
    clean,prof,sm,pitch,pk,rules=columns(b,top,bot)
    print(p,'pitch',pitch,'gutters',list(pk),'rules',rules)
    vis=im.copy()
    for x in pk: cv2.line(vis,(int(x),top),(int(x),bot),(0,0,255),6)
    for a,c in rules: cv2.rectangle(vis,(a,top),(c,bot),(255,0,0),4)
    cv2.imwrite(f'/home/user/zgwork/cols_{p}.jpg',cv2.resize(vis,None,fx=0.3,fy=0.3))

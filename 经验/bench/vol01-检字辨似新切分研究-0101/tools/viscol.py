import sys,json,cv2
p,ci=int(sys.argv[1]),int(sys.argv[2])
im=cv2.imread(f'/home/user/zg1raw/{p}.png'); out=json.load(open(f'/home/user/zgwork/seg_{p}.json'))
pins=[json.loads(l) for l in open('/home/user/993dm79nup-zi-guan-ji-an-fu-jin-lan-tang-cang-ban/经验/bench/vol01-检字辨似参阅-钉列沙箱-1224/pins-173.jsonl')]
col=out[ci-1]; a,c=col['x']; L=im.copy(); R=im.copy()
C={'big':(0,170,0),'a':(0,140,255),'b':(220,120,0),'ring':(200,0,200)}
for cl in col['cells']:
    x0,y0,x1,y1=cl['box']; cv2.rectangle(L,(x0,y0),(x1,y1),C[cl['t']],4)
KM={'char':'big','jiazhu_a':'a','jiazhu_b':'b','jiazhu_solo':'big'}
r=[r for r in pins if r['anchor']['page']==p and r['anchor']['col']==ci][0]
m=(a+c)//2
for e in r['expected']['cells']:
    t=KM[e['kind']]; xa,xb=(a,c) if t=='big' else ((m,c) if t=='a' else (a,m))
    cv2.rectangle(R,(xa+4,int(e['y0'])),(xb-4,int(e['y1'])),C[t],4)
top,bot=900,3650
A=L[top:bot,a-5:c+5]; B=R[top:bot,a-5:c+5]
h=A.shape[0]//2
img=cv2.hconcat([A[:h],B[:h],A[h:2*h],B[h:2*h]])
cv2.imwrite(f'/home/user/zgwork/vc_{p}_{ci}.jpg',cv2.resize(img,None,fx=0.7,fy=0.7))

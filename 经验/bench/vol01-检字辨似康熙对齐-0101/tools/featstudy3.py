import sys,pickle,numpy as np,cv2; sys.path.insert(0,'.')
from ocr import read
from sklearn.metrics import roc_auc_score
rows=pickle.load(open('/home/user/zgwork/feat_dev.pkl','rb'))
ims={p:cv2.imread(f'/home/user/zg1raw/{p}.png') for p in set(r['p'] for r in rows)}
for p in ims:
    R=[r for r in rows if r['p']==p]
    res=read(ims[p],[r['box'] for r in R])
    for r,(t,s) in zip(R,res): r['ocr_n']=len((t or '').strip()); r['ocr_s']=s; r['ocr_t']=t
pickle.dump(rows,open('/home/user/zgwork/feat_dev.pkl','wb'))
y=np.array([r['H'] for r in rows])
n=np.array([r['ocr_n'] for r in rows]); s=np.array([r['ocr_s'] for r in rows])
for k in range(0,4): print(k,'H',((n==k)&(y==1)).sum(),'N',((n==k)&(y==0)).sum())
print('auc n',roc_auc_score(y,-n), 'auc 1char*score',roc_auc_score(y,(n==1)*s))

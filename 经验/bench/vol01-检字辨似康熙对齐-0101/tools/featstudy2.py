import pickle,numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.mixture import GaussianMixture
from sklearn.metrics import roc_auc_score
rows=pickle.load(open('/home/user/zgwork/feat_dev.pkl','rb'))
K=['rl50','rl75','vrl75','sw90','dens','chan','w','ncc']
X=np.array([[float(r[k]) for k in K] for r in rows]); y=np.array([r['H'] for r in rows]); P=np.array([r['p'] for r in rows])
# LOPO logistic
pr=np.zeros(len(y))
for p in set(P):
    m=P==p; mu=X[~m].mean(0); sd=X[~m].std(0)+1e-6
    lr=LogisticRegression(max_iter=1000).fit((X[~m]-mu)/sd,y[~m]); pr[m]=lr.predict_proba((X[m]-mu)/sd)[:,1]
print('LOPO LR auc',round(roc_auc_score(y,pr),3),'acc@0.5',round(((pr>0.5)==y).mean(),3))
# unsupervised per page GMM
for ks in [['rl50','rl75','sw90'],['rl50','rl75','sw90','dens','chan'],K]:
    idx=[K.index(k) if k in K else None for k in ks]
    Xs=np.array([[float(r[k]) for k in ks] for r in rows])
    pg=np.zeros(len(y))
    for p in set(P):
        m=P==p; Z=(Xs[m]-Xs[m].mean(0))/(Xs[m].std(0)+1e-6)
        g=GaussianMixture(2,covariance_type='full',random_state=0,n_init=5).fit(Z)
        hi=np.argmax(g.means_[:,0]); pg[m]=g.predict_proba(Z)[:,hi]
    print(ks,'GMM auc',round(roc_auc_score(y,pg),3),'acc',round(((pg>0.5)==y).mean(),3))
print('rl50 alone acc best', max(((X[:,0]>t)==y).mean() for t in np.unique(X[:,0])))

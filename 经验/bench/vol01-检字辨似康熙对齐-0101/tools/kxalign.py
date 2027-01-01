"""把一页切出的格逐格识别，按阅读顺序拼成串，和康熙字典卷首检字/辨似文本做局部对齐，算格级吻合率（无标注核对）。"""
import sys,json,re
sys.path.insert(0,'/home/user/zgseg')
KX=open('/home/user/kx/corpus/kx_wyg_kanripo_v01.txt').read().replace('\n','').replace('　','')
def kx_section(kind):
    i=KX.find('檢字(凡疑難字'); j=KX.find('辨似(筆畫近似')
    if kind=='jianzi': return KX[i:j]
    e=KX.find('御定康熙字典',j+10)
    return KX[j:e]
def sw_align(a,b,match=2,mis=-1,gap=-1):
    """Smith-Waterman local alignment, returns list of (i,j) matched pairs and score"""
    import numpy as np
    n,m=len(a),len(b); H=np.zeros((n+1,m+1),np.float32); T=np.zeros((n+1,m+1),np.int8)
    for i in range(1,n+1):
        ai=a[i-1]
        for j in range(1,m+1):
            d=H[i-1,j-1]+(match if ai==b[j-1] else mis); u=H[i-1,j]+gap; l=H[i,j-1]+gap
            v=max(0,d,u,l); H[i,j]=v; T[i,j]=0 if v==0 else (1 if v==d else (2 if v==u else 3))
    i,j=divmod(int(H.argmax()),m+1); pairs=[]
    while i>0 and j>0 and T[i,j]:
        if T[i,j]==1: pairs.append((i-1,j-1)); i-=1; j-=1
        elif T[i,j]==2: i-=1
        else: j-=1
    return pairs[::-1], float(H.max())

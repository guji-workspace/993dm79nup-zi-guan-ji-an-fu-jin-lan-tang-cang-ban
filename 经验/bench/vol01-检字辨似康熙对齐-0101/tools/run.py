import sys, json, numpy as np, cv2
sys.path.insert(0,'/home/user/zgseg')
from grid import page_columns
from seg import *

PROFILE={'jianzi':dict(ncols=10,pitch=194,Lfull=1.0,Lsmall=0.6,nozones=True),
         'bianshi':dict(ncols=8,pitch=242,Lfull=0.46,Lsmall=0.44)}
OCR=True
BOLD=True
GRAMMAR=True
MODE2D=False
KIND_SPLIT=115
def kind_of(p): return 'jianzi' if p<=KIND_SPLIT else 'bianshi'

def clean_strip(S):
    S=S.copy(); h,w=S.shape
    v=cv2.morphologyEx(S,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_RECT,(1,60)))
    cov=(v>0).sum(0)/h
    for x in range(w):
        if (x<0.22*w or x>0.78*w) and cov[max(0,x-2):x+3].max()>0.22:
            S[:,max(0,x-3):x+4]=0
    v2=cv2.morphologyEx(S,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_RECT,(1,30)))
    cov2=(v2>0).sum(0)/h
    for x in list(range(0,int(0.06*w)))+list(range(int(0.94*w),w)):
        if cov2[x]>0.10: S[:,max(0,x-2):x+3]=0
    nl,lab,st,_=cv2.connectedComponentsWithStats(S,8)
    for i in range(1,nl):
        x,y,ww,hh,a=st[i]
        thin_v = ww<=14 and hh>=50 and (x<=12 or x+ww>=w-12)
        thin_h = hh<=14 and ww>=0.45*w
        edge_v = hh>=300 and ww<=25
        if thin_v or thin_h or edge_v: S[lab==i]=0
    return S

def xgap_split(S,bb,w):
    """return divider x if unit box contains two glyphs side by side (white channel in central band)"""
    x0,y0,x1,y1=bb; sub=S[y0:y1,x0:x1]>0; xp=sub.sum(0)
    a0,a1=int((x1-x0)*0.2),int((x1-x0)*0.8); best=0;bx=-1;run=0
    for i in range(a0,a1):
        run=run+1 if xp[i]<=0 else 0
        if run>best: best=run;bx=i-run//2
    return (x0+bx) if best>=5 else None

def run_col(S, colw, pr, thr=1):
    S=clean_strip(S)
    h,w=S.shape
    Lf=pr['Lfull']*pr['pitch']; Ls=pr['Lsmall']*pr['pitch']
    z,divr,t=zones2(S,Ls)
    if pr.get('nozones'): z=np.where(t>0,0,-1)
    # runs
    runs=[]; y=0
    while y<h:
        k=z[y]; j=y
        while j+1<h and z[j+1]==k: j+=1
        runs.append([int(k),y,j+1]); y=j+1
    # attach blanks to nothing; short split runs -> full
    for r in runs:
        if r[0]==1 and r[2]-r[1]<0.35*Ls: r[0]=0
    # merge consecutive same kind across blanks shorter than 0.3 Ls
    mr=[]
    for r in runs:
        if r[0]==-1 and r[2]-r[1]<0.3*Ls and mr: 
            mr[-1][2]=r[2]; continue
        if mr and mr[-1][0]==r[0]: mr[-1][2]=r[2]
        else: mr.append(r)
    cells=[]
    for k,y0,y1 in mr:
        if k==-1: continue
        if k==1:
            # 林-rule: single row, halves aligned, narrow gap -> full
            cx=int(np.median(divr[y0:y1]))
            bR=tight(S,y0,y1,cx,w); bL=tight(S,y0,y1,0,cx)
            if bR and bL and (y1-y0)<1.3*Ls:
                gap=bR[0]-bL[2]; al=abs(bR[1]-bL[1])+abs(bR[3]-bL[3])
                if gap<0.08*w and al<0.15*(y1-y0): k=0
        if k==0:
            for u0,u1 in dp_split(t,y0,y1,Lf,thr,Ls=Ls):
                bb=tight(S,u0,u1,0,w)
                if bb is None: continue
                if (bb[3]-bb[1])<=8 and (bb[2]-bb[0])<=8: continue
                if is_ring(S,bb) and (bb[2]-bb[0])<0.4*w:
                    cells.append(dict(t='ring',box=bb)); continue
                if pr.get('nozones') and (bb[3]-bb[1])<0.72*Lf:
                    dx=xgap_split(S,bb,w)
                    if dx is not None:
                        for sub,xa,xb in (('a',dx,w),('b',0,dx)):
                            b2=tight(S,bb[1],bb[3],xa,xb)
                            if b2: cells.append(dict(t=sub,box=b2))
                        continue
                cells.append(dict(t='big',box=bb))
        else:
            cx=int(np.median(divr[y0:y1]))
            for sub,x0,x1 in (('a',cx,w),('b',0,cx)):
                tt=(S[:,x0:x1]>0).sum(1)
                for u0,u1 in dp_split(tt,y0,y1,Ls,thr):
                    bb=tight(S,u0,u1,x0,x1)
                    if bb is None: continue
                    cells.append(dict(t=sub,box=bb,zone=(y0,y1)))
    # drop specks (、 dots, residue) : ink < 0.12 of median cell ink
    if cells:
        inks=[int((S[c['box'][1]:c['box'][3],c['box'][0]:c['box'][2]]>0).sum()) for c in cells]
        med=float(np.median(inks))
        cells=[c for c,k in zip(cells,inks) if c['t']=='ring' or k>=(0.04 if pr.get('nozones') else 0.12)*med]
    return cells

def run_page(p):
    pr=PROFILE[kind_of(p)]
    d=page_columns(p,pr['ncols'],pr['pitch']); pr=dict(pr,pitch=d['pitch'])
    top,bot=d['top'],d['bot']; out=[]
    for ci,(a,c) in enumerate(d['cols']):
        S=d['clean'][top+8:bot-8, a+9:c-9]
        if MODE2D and kind_of(p)=='bianshi':
            import cc2d; cells=cc2d.seg_col2d(clean_strip(S),c-a,pr)
        else:
            cells=run_col(S,c-a,pr)
        for cl in cells:
            x0,y0,x1,y1=cl['box']; cl['box']=[int(x0+a+9),int(y0+top+8),int(x1+a+9),int(y1+top+8)]
            cl.pop('zone',None)
        out.append(dict(col=ci+1,x=[int(a),int(c)],cells=cells,Lf=pr['Lfull']*pr['pitch']))
    if kind_of(p)=='bianshi' and BOLD:
        lg=[]
        if GRAMMAR==3:
            import pairhead; pairhead.relabel(d['clean'],out,lg)
        elif GRAMMAR==2:
            import grammar2; d['gram']=grammar2.relabel(d['im'],d['clean'],out,lg)
        elif GRAMMAR:
            from grammar import relabel_grammar; relabel_grammar(d['clean'],out,lg)
        else:
            from boldness import relabel_page; relabel_page(d['clean'],out,lg)
        d.setdefault('log',[]).extend(lg)
    if OCR:
        from arbitrate import arbitrate_col
        log=[]
        for col in out: arbitrate_col(d['im'],d['clean'],col,kind_of(p),log)
        d['log']=log
    return d,out

def draw(d,out,path):
    vis=d['im'].copy()
    C={'big':(0,170,0),'a':(0,140,255),'b':(220,120,0),'ring':(200,0,200)}
    for col in out:
        a,c=col['x']; cv2.rectangle(vis,(a,d['top']),(c,d['bot']),(120,120,120),2)
        for cl in col['cells']:
            x0,y0,x1,y1=cl['box']; cv2.rectangle(vis,(x0,y0),(x1,y1),C[cl['t']],5)
    s=1600/vis.shape[1]; cv2.imwrite(path,cv2.resize(vis,None,fx=s,fy=s,interpolation=cv2.INTER_AREA),[cv2.IMWRITE_JPEG_QUALITY,85])

if __name__=='__main__':
    for p in map(int,sys.argv[1:]):
        d,out=run_page(p)
        json.dump(out,open(f'/home/user/zgwork/seg_{p}.json','w'),ensure_ascii=False)
        draw(d,out,f'/home/user/zgwork/seg_{p}.jpg')
        from collections import Counter
        for l in d.get('log',[]): print('  ',l)
        print(p, Counter(cl['t'] for col in out for cl in col['cells']))

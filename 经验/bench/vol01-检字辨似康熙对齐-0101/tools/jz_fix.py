import sys,json,numpy as np,cv2
sys.path.insert(0,'/home/user/zgseg')
import run
from bu_template import build, score, best_left_part
from seg import tight
def fix_page(p, log):
    run.OCR=False
    d,out=run.run_page(p); S=d['clean']
    bs=[c['box'] for col in out for c in col['cells'] if c['t']=='b']
    T=build(S,bs)
    if T is None: return d,out,None
    sb=[score(S,b,T) for b in bs]
    bigs=[(col,c) for col in out for c in col['cells'] if c['t']=='big']
    sg=[score(S,c['box'],T) for _,c in bigs]
    thr=(np.median(sb)+np.percentile(sg,90))/2   # 自校：部的分数 vs 大字分数
    bw=int(np.median([b[2]-b[0] for b in bs])); bh=int(np.median([b[3]-b[1] for b in bs]))
    Lf=out[0]['Lf']
    nfix=0
    for col,c in bigs:
        x0,y0,x1,y1=c['box']
        if (y1-y0)>0.85*Lf: continue
        s,bx=best_left_part(S,c['box'],T,bw,bh)
        if s>=thr and bx:
            bb=tight(S,bx[1],bx[1],0,0) if False else None
            b_box=[int(v) for v in bx]; a_box=tight(S,y0,y1,bx[2],x1)
            b_t=tight(S,y0,y1,bx[0],bx[2])
            if a_box and b_t:
                c['t']='_drop'
                col['cells'] += [dict(t='a',box=[int(v) for v in a_box],why='bu-tpl'),dict(t='b',box=[int(v) for v in b_t],why='bu-tpl')]
                nfix+=1; log.append((p,col['col'],c['box'],round(s,2)))
    for col in out:
        col['cells']=[c for c in col['cells'] if c['t']!='_drop']; col['cells'].sort(key=lambda c:(c['box'][1],-c['box'][0]))
    return d,out,dict(thr=round(thr,2),bu_med=round(float(np.median(sb)),2),big_p90=round(float(np.percentile(sg,90)),2),fixed=nfix)
if __name__=='__main__':
    for p in map(int,sys.argv[1:]):
        log=[]; d,out,info=fix_page(p,log); print(p,info,log)
        run.draw(d,out,f'/home/user/zgwork/jzfix_{p}.jpg'); json.dump(out,open(f'/home/user/zgwork/jzfix_{p}.json','w'),ensure_ascii=False)

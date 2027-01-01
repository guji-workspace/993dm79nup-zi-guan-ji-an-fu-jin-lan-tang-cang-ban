"""检字表：部字模板 + 康熙检字部首串强制对齐。对不上的只标记、留原图证据，不拿康熙改字貫。"""
import sys,json,re,numpy as np,cv2
sys.path.insert(0,'/home/user/zgseg')
import run
from bu_template import build, score, best_left_part
from seg import tight
from ocr import read
from kxalign import kx_section, sw_align
KXJ=kx_section('jianzi')
KXM=['首' if m=='' else m for m in re.findall(r'\(([^()]*?)部(?:首)?\)',KXJ)]

def split_at(S,col,c,bx,why):
    x0,y0,x1,y1=c['box']; a=tight(S,y0,y1,bx[2],x1); b=tight(S,y0,y1,bx[0],bx[2])
    if not(a and b): return False
    c['t']='_drop'
    col['cells'] += [dict(t='a',box=[int(v) for v in a],why=why),dict(t='b',box=[int(v) for v in b],why=why)]
    return True

def seq_items(out):
    """reading order items: ('B',col,cell) or ('M',col,a,b)"""
    it=[]
    for col in out:
        cells=sorted(col['cells'],key=lambda c:c['box'][1]); i=0
        while i<len(cells):
            c=cells[i]
            if c['t'] in ('a','b'):
                grp=[c]; j=i+1
                while j<len(cells) and cells[j]['t'] in('a','b') and cells[j]['box'][1]<c['box'][3]: grp.append(cells[j]); j+=1
                a=[g for g in grp if g['t']=='a']; b=[g for g in grp if g['t']=='b']
                it.append(('M',col,a[0] if a else None,b[0] if b else None)); i=j
            else:
                if c['t']=='big': it.append(('B',col,c))
                i+=1
    return it

def page(p, ev_dir='/home/user/zgwork/ev'):
    import os; os.makedirs(ev_dir,exist_ok=True)
    run.OCR=False
    d,out=run.run_page(p); S=d['clean']; im=d['im']; Lf=out[0]['Lf']; log=[]
    # 1) template from b cells; verify existing splits (b must look like 部)
    bs=[c['box'] for col in out for c in col['cells'] if c['t']=='b']
    T=build(S,bs); sb=np.array([score(S,b,T) for b in bs])
    bigs=[(col,c) for col in out for c in col['cells'] if c['t']=='big']
    sg=np.array([score(S,c['box'],T) for _,c in bigs])
    thr=float((np.median(sb)+np.percentile(sg,90))/2) if len(sb) and len(sg) and T is not None else 9.0
    for col in out:
        for c in list(col['cells']):
            if c['t']=='b' and score(S,c['box'],T)<0.8*thr:
                # revert pair to big
                a=[x for x in col['cells'] if x['t']=='a' and abs(x['box'][1]-c['box'][1])<0.5*(c['box'][3]-c['box'][1])]
                if a:
                    a=a[0]; m=[min(a['box'][0],c['box'][0]),min(a['box'][1],c['box'][1]),max(a['box'][2],c['box'][2]),max(a['box'][3],c['box'][3])]
                    a['t']='_drop'; c['t']='_drop'; col['cells'].append(dict(t='big',box=m,why='not-bu')); log.append(('revert',col['col'],m))
        col['cells']=[x for x in col['cells'] if x['t']!='_drop']
    bw=int(np.median([b[2]-b[0] for b in bs]))
    for col in out:
        for c in list(col['cells']):
            if c['t']!='big': continue
            h=c['box'][3]-c['box'][1]
            if h>0.85*Lf: continue
            need=thr if h<=0.72*Lf else max(thr+0.1,0.5)
            s,bx=best_left_part(S,c['box'],T,bw,0)
            if bx and s>=need and split_at(S,col,c,bx,'bu-tpl'): log.append(('tpl',col['col'],c['box'],round(s,2)))
        col['cells']=[x for x in col['cells'] if x['t']!='_drop']
    # 2) OCR radicals, align with Kangxi radical sequence
    it=seq_items(out)
    Ms=[x for x in it if x[0]=='M']
    rr=read(d['im'],[x[2]['box'] if x[2] else x[3]['box'] for x in Ms])
    rad=''.join((t[:1] if t else '?') for t,_ in rr)
    pairs,sc=sw_align(rad,''.join(KXM),match=3,mis=-1,gap=-1)
    res=dict(p=p,thr=round(thr,2),markers=len(Ms),ocr=rad)
    if not pairs: res['aligned']=0; return d,out,res,log
    mi={i:j for i,j in pairs}; jm={j:i for i,j in pairs}
    j0,j1=pairs[0][1],pairs[-1][1]
    res.update(kx=''.join(KXM[j0:j1+1]), aligned=len(pairs), same=sum(1 for i,j in pairs if rad[i]==KXM[j]))
    # 3) Kangxi markers with no counterpart inside span -> search big cells between neighbours
    idx_of={id(x):k for k,x in enumerate(it)}
    added=[]; missing=[]
    for j in range(j0,j1+1):
        if j in jm: continue
        prev=max([jj for jj in jm if jj<j],default=None); nxt=min([jj for jj in jm if jj>j],default=None)
        if prev is None or nxt is None: continue
        k0=idx_of[id(Ms[jm[prev]])]; k1=idx_of[id(Ms[jm[nxt]])]
        cands=[x for x in it[k0+1:k1] if x[0]=='B' and (x[2]['box'][3]-x[2]['box'][1])<=0.8*Lf]
        best=None
        for x in cands:
            s,bx=best_left_part(S,x[2]['box'],T,bw,0)
            if bx and (best is None or s>best[0]): best=(s,x,bx)
        ok_bu=False
        if best and best[0]>=thr:
            from ocr import read as _rd
            _b=best[1][2]['box']; _xm=(_b[0]+_b[2])//2
            _r=_rd(im,[_b,[_b[0],_b[1],_xm,_b[3]]]); ok_bu=('部' in (_r[0][0] or '')) or ((_r[1][0] or '').strip()=='部')
        if ok_bu and split_at(S,best[1][1],best[1][2],best[2],'kx-align'):
            added.append((KXM[j],best[1][1]['col'],best[1][2]['box'],round(best[0],2)))
        else:
            missing.append((KXM[j], best[1][1]['col'] if best else None, best[1][2]['box'] if best else None))
    for col in out: col['cells']=[x for x in col['cells'] if x['t']!='_drop']
    extra=[(rad[i],Ms[i][1]['col'],(Ms[i][2] or Ms[i][3])['box']) for i in range(len(Ms)) if i not in mi and pairs[0][0]<i<pairs[-1][0]]
    diff=[(rad[i],KXM[j],Ms[i][1]['col'],(Ms[i][2] or Ms[i][3])['box']) for i,j in pairs if rad[i]!=KXM[j]]
    res.update(added=added, kx_only=missing, zg_only=extra, ocr_diff=diff)
    # evidence sheet: crops of every non-identical item
    crops=[]
    for lab,items in (('kx_only',[(m[0],m[2]) for m in missing if m[2]]),('zg_only',[(e[0],e[2]) for e in extra]),('diff',[(f'{x[0]}/{x[1]}',x[3]) for x in diff]),('added',[(a[0],a[2]) for a in added])):
        for t,b in items:
            c=d['im'][b[1]-10:b[3]+10,b[0]-10:b[2]+10].copy(); c=cv2.resize(c,(200,int(200*c.shape[0]/max(1,c.shape[1]))))
            c=cv2.copyMakeBorder(c,40,5,5,5,cv2.BORDER_CONSTANT,value=(255,255,255))
            cv2.putText(c,lab,(5,28),cv2.FONT_HERSHEY_SIMPLEX,0.8,(0,0,200),2); crops.append((c,t))
    if crops:
        H=max(c.shape[0] for c,_ in crops); row=[cv2.copyMakeBorder(c,0,H-c.shape[0],0,0,cv2.BORDER_CONSTANT,value=(255,255,255)) for c,_ in crops]
        cv2.imwrite(f'{ev_dir}/p{p}-对不上.jpg',cv2.hconcat(row))
        res['evidence_labels']=[t for _,t in crops]
    return d,out,res,log

if __name__=='__main__':
    import os
    PFX=os.environ.get('OUTP','/home/user/zgwork/jzal')
    if os.environ.get('KX'): import kxbook
    allr=[]
    for p in map(int,sys.argv[1:]):
        d,out,res,log=page(p, ev_dir=os.environ.get('EVD','/home/user/zgwork/ev'))
        run.draw(d,out,f'{PFX}_{p}.jpg'); json.dump(out,open(f'{PFX}_{p}.json','w'),ensure_ascii=False)
        print(json.dumps({k:v for k,v in res.items() if k not in('ocr','kx')},ensure_ascii=False),flush=True); allr.append(res)
    json.dump(allr,open(f'{PFX}_summary.json','w'),ensure_ascii=False,indent=1)

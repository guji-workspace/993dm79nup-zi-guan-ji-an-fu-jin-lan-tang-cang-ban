import sys,json
sys.path.insert(0,'/home/user/zgseg')
import run
PINS='/home/user/993dm79nup-zi-guan-ji-an-fu-jin-lan-tang-cang-ban/经验/bench/vol01-检字辨似参阅-钉列沙箱-1224/pins-173.jsonl'
KM={'char':'big','jiazhu_a':'a','jiazhu_b':'b','jiazhu_solo':'big'}
def ov_ok(p,q):
    ov=min(p[1],q[1])-max(p[0],q[0]); return ov>=0.6*min(p[1]-p[0],q[1]-q[0])
def norm_pred(pred):
    """○ 并入下一个字头（两种标注口径都认）"""
    P=sorted([dict(t=c['t'],box=list(c['box'])) for c in pred if (c['box'][3]-c['box'][1])>12], key=lambda c:c['box'][1])
    out=[]; pend=None
    for c in P:
        if c['t']=='ring': pend=c; continue
        if pend is not None and c['t']=='big' and c['box'][1]-pend['box'][3]<60:
            c['box'][1]=min(c['box'][1],pend['box'][1])
        pend=None; out.append(c)
    return out
def norm_exp(exp):
    E=sorted([dict(c) for c in exp], key=lambda c:c['y0']); out=[]
    i=0
    while i<len(E):
        c=E[i]
        if c['kind']=='char' and i+1<len(E) and E[i+1]['kind']=='char' and (c['y1']-c['y0'])<80 and abs(E[i+1]['y0']-c['y1'])<20:
            n=dict(E[i+1]); n['y0']=c['y0']; out.append(n); i+=2; continue
        out.append(c); i+=1
    return out
def col_score(exp,pred):
    ok=True; tp=0; ne=0; npd=0
    exp=norm_exp(exp); pred=norm_pred(pred)
    for t in ('big','a','b'):
        E=sorted((c['y0'],c['y1']) for c in exp if KM[c['kind']]==t)
        P=sorted((c['box'][1],c['box'][3]) for c in pred if c['t']==t and (c['box'][3]-c['box'][1])>12)
        ne+=len(E); npd+=len(P)
        # greedy match
        used=set()
        for e in E:
            for j,p_ in enumerate(P):
                if j not in used and ov_ok(e,p_): used.add(j); tp+=1; break
        if len(E)!=len(P) or len(used)!=len(E): ok=False
    return ok,tp,ne,npd
def main(pages, ocr):
    run.OCR=ocr
    pins=[json.loads(l) for l in open(PINS)]
    tot=[0,0,0,0,0]
    for p in pages:
        d,out=run.run_page(p)
        json.dump(out,open(f'/home/user/zgwork/seg_{p}{"_ocr" if ocr else ""}.json','w'),ensure_ascii=False)
        run.draw(d,out,f'/home/user/zgwork/seg_{p}{"_ocr" if ocr else ""}.jpg')
        for r in pins:
            if r['anchor']['page']!=p: continue
            ci=r['anchor']['col']; pred=out[ci-1]['cells'] if ci<=len(out) else []
            ok,tp,ne,npd=col_score(r['expected']['cells'],pred)
            tot[0]+=ok; tot[1]+=1; tot[2]+=tp; tot[3]+=ne; tot[4]+=npd
            print(p,ci,'PASS' if ok else 'fail',tp,ne,npd)
    P=tot[2]/max(tot[4],1); R=tot[2]/max(tot[3],1)
    print(f'OCR={ocr} 列全对 {tot[0]}/{tot[1]}  格召回 {R:.3f} 格精度 {P:.3f}')
if __name__=='__main__':
    main([119,128,131,132,135], sys.argv[1]=='1')

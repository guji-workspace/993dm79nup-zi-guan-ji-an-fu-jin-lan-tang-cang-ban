"""辨似：康熙辨似字头串约束。字头假设（合并框识别）出现在康熙本段字头里 -> 定为字头；不在且笔画细 -> 拆成双行小字。
康熙只当证据：字貫自己的字头/次序差别保留并出证据图，不改字。"""
import sys,json,re,os,numpy as np,cv2
sys.path.insert(0,'/home/user/zgseg')
import run
from ocr import read
from kxalign import kx_section, sw_align
from pairs import aligned_pairs
from boldness import feat, _tight
KXB=kx_section('bianshi')
def kx_heads(t):
    # head = char right before '(' that is not ')' ; also chars not in parens
    heads=[]; depth=0
    for i,ch in enumerate(t):
        if ch=='(': depth+=1; continue
        if ch==')': depth-=1; continue
        if depth==0 and not ch.isspace() and ch not in '〓': heads.append(ch)
    return ''.join(heads)
KH=re.sub('[二三四五]字相似','',kx_heads(KXB[KXB.find(')')+1:]))
def page(p, ev_dir='/home/user/zgwork/ev'):
    os.makedirs(ev_dir,exist_ok=True)
    run.OCR=False; run.BOLD=True
    d,out=run.run_page(p); S=d['clean']; im=d['im']
    # candidates
    bigs=[(col,c) for col in out for c in col['cells'] if c['t']=='big']
    prs=[]
    for col in out:
        w=col['x'][1]-col['x'][0]
        for a,b,gap,al in aligned_pairs(col['cells'],w):
            if al>0.7 and gap<0.15*w: prs.append((col,a,b))
    mboxes=[[min(a['box'][0],b['box'][0]),min(a['box'][1],b['box'][1]),max(a['box'][2],b['box'][2]),max(a['box'][3],b['box'][3])] for _,a,b in prs]
    r=read(im,[c['box'] for _,c in bigs]+mboxes)
    rb,rm=r[:len(bigs)],r[len(bigs):]
    hs=''.join((t[:1] if t else '?') for t,_ in rb)
    pairs,sc=sw_align(hs,KH,match=5,mis=-0.5,gap=-0.4)
    if not pairs: return d,out,dict(p=p,aligned=0),[]
    j0,j1=pairs[0][1],pairs[-1][1]
    LH=set(KH[max(0,j0-20):j1+21])
    log=[]
    # pairs whose merged reading is a Kangxi head here -> head
    used=set()
    for (col,a,b),m,(t,s) in zip(prs,mboxes,rm):
        ch=t[:1] if t else ''
        if ch and ch in LH and s>=0.5 and len(t.strip())==1 and id(a) not in used and id(b) not in used:
            a['t']='_drop'; b['t']='_drop'; used|={id(a),id(b)}
            col['cells'].append(dict(t='big',box=m,why='kx-head',ocr=ch)); log.append(('merge',col['col'],m,ch))
    # heavy-classified heads whose reading is not a Kangxi head, are light-ish and wide, and read as 2 chars -> split
    for (col,c),(t,s) in zip(bigs,rb):
        w=col['x'][1]-col['x'][0]; ch=t[:1] if t else ''
        if c.get('why')=='bold' and ch not in LH and len(t.strip())>=2 and (c['box'][2]-c['box'][0])>0.6*w:
            x0,y0,x1,y1=c['box']; xp=(S[y0:y1,x0:x1]>0).sum(0).astype(float)
            a_,b_=int(len(xp)*0.3),int(len(xp)*0.7); dx=x0+a_+int(np.argmin(np.convolve(xp,np.ones(5)/5,'same')[a_:b_]))
            A=_tight(S,dx,y0,x1,y1); B=_tight(S,x0,y0,dx,y1)
            if A and B:
                c['t']='_drop'; col['cells']+=[dict(t='a',box=A,why='kx-note'),dict(t='b',box=B,why='kx-note')]; log.append(('split',col['col'],c['box'],t))
    for col in out:
        col['cells']=[x for x in col['cells'] if x['t']!='_drop']; col['cells'].sort(key=lambda c:(c['box'][1],-c['box'][0]))
    # final head report
    fb=[(col,c) for col in out for c in col['cells'] if c['t']=='big' and (c['box'][3]-c['box'][1])>40]
    fr=read(im,[c['box'] for _,c in fb]); fs=''.join((t[:1] if t else '?') for t,_ in fr)
    pr2,_=sw_align(fs,KH,match=5,mis=-0.5,gap=-0.4)
    same=sum(1 for i,j in pr2 if fs[i]==KH[j])
    k0,k1=(pr2[0][1],pr2[-1][1]) if pr2 else (0,-1)
    matched_i={i for i,j in pr2 if fs[i]==KH[j]}; matched_j={j for i,j in pr2 if fs[i]==KH[j]}
    zg_only=[(fs[i],fb[i][0]['col'],fb[i][1]['box']) for i in range(len(fs)) if i not in matched_i and (pr2 and pr2[0][0]<=i<=pr2[-1][0])]
    kx_only=[KH[j] for j in range(k0,k1+1) if j not in matched_j]
    res=dict(p=p,heads=len(fs),kx_span=k1-k0+1,head_match=same,zg_only=len(zg_only),kx_only=''.join(kx_only),merges=sum(1 for l in log if l[0]=='merge'),splits=sum(1 for l in log if l[0]=='split'))
    # evidence
    crops=[]
    for t,ci,b in zg_only[:40]:
        c=im[max(0,b[1]-8):b[3]+8,max(0,b[0]-8):b[2]+8].copy(); c=cv2.resize(c,(160,int(160*c.shape[0]/max(1,c.shape[1]))))
        c=cv2.copyMakeBorder(c,34,4,4,4,cv2.BORDER_CONSTANT,value=(255,255,255)); cv2.putText(c,f'{ci}',(5,26),cv2.FONT_HERSHEY_SIMPLEX,0.8,(0,0,200),2); crops.append(c)
    if crops:
        H=max(c.shape[0] for c in crops); cv2.imwrite(f'{ev_dir}/bs{p}-字头不在康熙.jpg',cv2.hconcat([cv2.copyMakeBorder(c,0,H-c.shape[0],0,0,cv2.BORDER_CONSTANT,value=(255,255,255)) for c in crops]))
    res['zg_only_chars']=''.join(z[0] for z in zg_only)
    return d,out,res,log
if __name__=='__main__':
    allr=[]
    for p in map(int,sys.argv[1:]):
        d,out,res,log=page(p)
        run.draw(d,out,f'/home/user/zgwork/bsal_{p}.jpg'); json.dump(out,open(f'/home/user/zgwork/bsal_{p}.json','w'),ensure_ascii=False)
        print(json.dumps(res,ensure_ascii=False),flush=True); allr.append(res)
    json.dump(allr,open(f'/home/user/zgwork/bsal_summary_{sys.argv[1]}.json','w'),ensure_ascii=False,indent=1)

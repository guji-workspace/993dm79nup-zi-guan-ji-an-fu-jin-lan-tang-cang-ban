import numpy as np
from ocr import read
from sw import stroke_width
from pairs import aligned_pairs
def xvalley(S, box):
    x0,y0,x1,y1=box; xp=(S[y0:y1,x0:x1]>0).sum(0).astype(float)
    a,b=int(len(xp)*0.3),int(len(xp)*0.7)
    return x0+a+int(np.argmin(np.convolve(xp,np.ones(5)/5,'same')[a:b]))
def tight(S,x0,y0,x1,y1):
    sub=S[y0:y1,x0:x1]>0; ys=np.where(sub.any(1))[0]; xs=np.where(sub.any(0))[0]
    if len(ys)==0: return None
    return [x0+int(xs[0]),y0+int(ys[0]),x0+int(xs[-1])+1,y0+int(ys[-1])+1]
def arbitrate_col(im, S, col, kind, log):
    """S: page clean binary; col: dict with x, cells (page coords)"""
    w=col['x'][1]-col['x'][0]; cells=col['cells']
    # 1) wide full units read as 2+ chars -> split
    bigs=[c for c in cells if c['t']=='big' and (c['box'][2]-c['box'][0])>0.55*w]
    rs=read(im,[c['box'] for c in bigs])
    new=[]
    for c,(txt,sc) in zip(bigs,rs):
        c['ocr']=[txt,round(sc,3)]
        n=len([ch for ch in txt if ch.strip() and ch not in '、，。.,·'])
        small=(c['box'][3]-c['box'][1]) < (0.72*col['Lf'])
        if n>=2 and (kind=='bianshi' or small):
            dx=xvalley(S,c['box']); x0,y0,x1,y1=c['box']
            ba=tight(S,dx,y0,x1,y1); bb=tight(S,x0,y0,dx,y1)
            if ba and bb:
                c['t']='_drop'; new += [dict(t='a',box=ba,why='ocr2'),dict(t='b',box=bb,why='ocr2')]
                log.append(('split',col['col'],c['box'],txt))
    cells=[c for c in cells if c['t']!='_drop']+new
    if kind=='bianshi':
        # 2) aligned a/b pairs that are one big left-right char -> merge
        prs=[(a,b) for a,b,gap,al in aligned_pairs(cells,w) if al>0.75 and gap<0.12*w]
        boxes=[]
        for a,b in prs:
            m=[min(a['box'][0],b['box'][0]),min(a['box'][1],b['box'][1]),max(a['box'][2],b['box'][2]),max(a['box'][3],b['box'][3])]
            boxes += [m,a['box'],b['box']]
        rs=read(im,boxes)
        used=set()
        for i,(a,b) in enumerate(prs):
            (tm,sm),(ta,sa),(tb,sb)=rs[3*i:3*i+3]
            m=boxes[3*i]
            swm=stroke_width(S[m[1]:m[3],m[0]:m[2]])
            one=len(tm.strip())==1
            if one and sm>=0.85 and (swm>=5.8 or min(sa,sb)<0.5) and id(a) not in used and id(b) not in used:
                a['t']='_drop'; b['t']='_drop'; used|={id(a),id(b)}
                cells.append(dict(t='big',box=m,why='ocr1',ocr=[tm,round(sm,3)]))
                log.append(('merge',col['col'],m,tm,round(sm,2),ta,tb,round(swm,1)))
        cells=[c for c in cells if c['t']!='_drop']
    cells.sort(key=lambda c:(c['box'][1], -c['box'][0]))
    col['cells']=cells
    return col

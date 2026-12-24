# 宽口径：段型、各行字数相同，且每个字的区间与对方对应字区间重叠 ≥0.6×较短者（检字总目组间留大片空白，按格界差比会冤枉）
def rows(segs):
    out=[]
    for s in segs:
        if s['type']=='jiazhu': out.append(('j',s['a']['bounds'],s['b']['bounds']))
        else: out.append(('l',s['bounds']))
    return out
def iv_ok(b1,b2):
    if len(b1)!=len(b2): return False
    for i in range(len(b1)-1):
        a0,a1,c0,c1=b1[i],b1[i+1],b2[i],b2[i+1]
        ov=min(a1,c1)-max(a0,c0)
        if ov<0.6*min(a1-a0,c1-c0): return False
    return True
def same(x,y):
    if not x or not y: return (not x) and (not y)
    rx,ry=rows(x),rows(y)
    if [r[0] for r in rx]!=[r[0] for r in ry]: return False
    for u,v in zip(rx,ry):
        if u[0]=='j':
            if not (iv_ok(u[1],v[1]) and iv_ok(u[2],v[2])): return False
        elif not iv_ok(u[1],v[1]): return False
    return True

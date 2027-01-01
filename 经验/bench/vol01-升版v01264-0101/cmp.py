import json,sys,collections
O='/home/user/zg-sandbox/products/vol01/cell_shrink/'; N='/home/user/zg-up/products/vol01/cell_shrink/'
pages=[int(x) for x in sys.argv[1].split(',')]
def load(d,p):
    try: j=json.load(open(d+f'p{p:04d}.json'))
    except FileNotFoundError: return None
    return {(col['col']):[(c['id'],c['cell_type'],c['bbox_page']) for c in col['chars']] for col in j['char_index']['columns']}
def iou(a,b):
    x0=max(a[0],b[0]);y0=max(a[1],b[1]);x1=min(a[2],b[2]);y1=min(a[3],b[3])
    i=max(0,x1-x0)*max(0,y1-y0); u=(a[2]-a[0])*(a[3]-a[1])+(b[2]-b[0])*(b[3]-b[1])-i
    return i/u if u else 0
tot=collections.Counter(); rows=[]
for p in pages:
    o=load(O,p); n=load(N,p)
    if n is None: rows.append((p,'新产物缺')); continue
    if o is None: rows.append((p,'旧产物缺')); continue
    for col in sorted(set(o)|set(n)):
        a=o.get(col,[]); b=n.get(col,[])
        ta=[t for _,t,_ in a]; tb=[t for _,t,_ in b]
        if len(a)!=len(b): tot['列格数变']+=1; rows.append((p,col,f'格数 {len(a)}→{len(b)}')); continue
        bad=[(x[0].split(':',3)[3],round(iou(x[2],y[2]),2),x[1],y[1]) for x,y in zip(a,b) if iou(x[2],y[2])<0.7 or x[1]!=y[1]]
        tot['列']+=1
        if bad: tot['列有格变']+=1; rows.append((p,col,bad))
        else: tot['列不变']+=1
print(dict(tot))
for r in rows: print(r)

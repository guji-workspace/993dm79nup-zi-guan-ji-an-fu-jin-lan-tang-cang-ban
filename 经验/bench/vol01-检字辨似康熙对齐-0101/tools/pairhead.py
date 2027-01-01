"""辨似 v3：左右对是不是一个字头，看三样版面量（无标注、每页自校）：
粗细 F（字头粗）、对的总宽 W/列宽（字头居中约 0.6 列宽，双行小注贴两边约 0.87）、两半间隙（字头两部件几乎无缝）。
每页把三量标准化后相加（F 取正，W、间隙取负），二均值定阈；○ 后第一个单位强制为字头。"""
import numpy as np
from rowunits import row_units
from boldness import feat, two_means
def relabel(S,out,log,force_ring=True):
    items=[]
    for col in out:
        w=col['x'][1]-col['x'][0]
        for u in row_units(col):
            items.append((col,u,w))
    P=[(col,u,w) for col,u,w in items if u['kind']=='pair']
    if len(P)<6: return
    F=np.array([feat(S,u['box']) for _,u,_ in P]); W=np.array([(u['box'][2]-u['box'][0])/w for _,u,w in P])
    G=np.array([(max(u['cells'][0]['box'][0],u['cells'][1]['box'][0])-min(u['cells'][0]['box'][2],u['cells'][1]['box'][2]))/w for _,u,w in P])
    z=lambda v:(v-v.mean())/(v.std()+1e-6)
    s=z(F)-z(W)-z(G); thr=two_means(s)[1]
    head=set(id(u) for (_,u,_),sc in zip(P,s) if sc>=thr)
    if force_ring:
        for col in out:
            us=row_units(col)
            for i,u in enumerate(us[:-1]):
                if u['kind']=='ring' and us[i+1]['kind']=='pair': head.add(('ring',col['col'],us[i+1]['box'][1]))
    n=0
    for col,u,w in P:
        if id(u) in head or ('ring',col['col'],u['box'][1]) in head:
            for c in u['cells']: c['t']='_drop'
            col['cells'].append(dict(t='big',box=u['box'],why='pairhead')); n+=1
    for col in out:
        col['cells']=[c for c in col['cells'] if c['t']!='_drop']; col['cells'].sort(key=lambda c:(c['box'][1],-c['box'][0]))
    log.append(('pairhead',round(float(thr),2),'merge',n,'of',len(P)))

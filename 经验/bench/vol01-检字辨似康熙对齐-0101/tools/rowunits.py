import numpy as np
from pairs import aligned_pairs
def row_units(col):
    """group cells into row-units: a big cell alone, or an aligned a/b pair, or a lone a/b"""
    w=col['x'][1]-col['x'][0]; cells=col['cells']
    used=set(); units=[]
    prs=sorted(aligned_pairs(cells,w), key=lambda t:-t[3])
    for a,b,gap,al in prs:
        if id(a) in used or id(b) in used or al<0.6: continue
        used|={id(a),id(b)}; units.append(dict(kind='pair',cells=[a,b],gap=gap))
    for c in cells:
        if id(c) not in used: units.append(dict(kind=c['t'],cells=[c]))
    for u in units:
        bx=[c['box'] for c in u['cells']]
        u['box']=[min(b[0] for b in bx),min(b[1] for b in bx),max(b[2] for b in bx),max(b[3] for b in bx)]
    units.sort(key=lambda u:u['box'][1]); return units

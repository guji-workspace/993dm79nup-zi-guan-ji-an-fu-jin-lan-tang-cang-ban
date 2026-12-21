# free_to_cells 几何 + cell_shrink 留下的格 → 伪 row_segment（给 blind-cut 工具用）
import json,glob,sys,os
P=sys.argv[1]; O=sys.argv[2]
for f in sorted(glob.glob(P+'/free_to_cells/p*.json')):
    pg=os.path.basename(f)
    try: cs=json.load(open(P+'/cell_shrink/'+pg))['char_index']['columns']
    except Exception: continue
    keep={(c['col'],ch.get('slot'),ch.get('sub')) for c in cs for ch in c['chars']}
    d=json.load(open(f))['cells']
    out=[]
    for c in d['columns']:
        cells=[x for x in c['cells'] if x.get('kind') not in ('blank',None) and (c['col'],x.get('slot'),x.get('sub')) in keep]
        out.append({'col':c['col'],'cells':cells})
    json.dump({'cells':{'columns':out}},open(O+'/'+pg,'w'),ensure_ascii=False)

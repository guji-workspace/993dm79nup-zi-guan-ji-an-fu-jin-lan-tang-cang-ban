import sys,json,collections
sys.meta_path=[f for f in sys.meta_path if 'editable' not in repr(f).lower()]
sys.path[:0]=['/home/user/wt-cv','/home/user/wt-mgr']
from pathlib import Path
from guji_manager import ai_hold as H
from guji_manager.basis_supplement import _variant,_tongjia_chars,_tongjia_pair
d=Path('/home/user/zg-ref/vol01')
old={}
for l in open('/root/.guji-data/main/993dm79nup/feedback/decisions/vol01.jsonl'):
    e=json.loads(l)
    if e.get('batch')=='A-993dm79nup-zixu798-ai-20261224': old[e['cell_key']]=e['value']
gm={}
for p in range(4,14):
    for col in json.load(open(d/f'glyph_match/p{p:04d}.json'))['glyph_match']['columns']:
        for c in col.get('chars') or []: gm[c['id']]=[x[0] if isinstance(x,list) else x.get('char') for x in (c.get('candidates') or [])][:4]
tj=_tongjia_chars(); c=collections.Counter(); rs=collections.Counter(); rows=[]
for k,ai in old.items():
    ref=H.ref_char_in_dir(d,k); mach=H.machine_char_in_dir(d,k); cands=gm.get(k)
    v=H.backing_verdict('整理本同字',ai,'',ref,mach,cands,variant=_variant,tongjia_chars=tj,tongjia_pair=_tongjia_pair)
    st='能补' if v['ok'] else ('取不到整理本字' if ref is None else ('整理本字不同' if ref!=ai else '同字但不收'))
    c[st]+=1
    if st=='同字但不收': rs[v['reason'].split('：')[0][:40]]+=1
    rows.append((k,ai,ref or '',mach or '',''.join(cands or []),st,v['reason']))
print(dict(c)); print(rs.most_common(5))
open(sys.argv[1] if len(sys.argv)>1 else 'meas.tsv','w').write('格号\tAI字\t整理本字\t机器首选\t候选前4\t结果\t原因\n'+''.join('\t'.join(r)+'\n' for r in rows))

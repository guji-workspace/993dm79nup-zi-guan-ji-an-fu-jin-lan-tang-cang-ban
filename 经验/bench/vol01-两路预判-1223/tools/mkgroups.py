import json,sys,os
cols=json.load(open(sys.argv[1])); tag=sys.argv[2]
bypage={}
for k,v in cols.items(): bypage.setdefault(int(k.split(':')[0]),{})[k]=v
for p,g in sorted(bypage.items()):
    for route in ('O','S'):
        G=f'{tag}{p:02d}{route}'; os.makedirs(f'work_{G}',exist_ok=True)
        json.dump(g,open(f'group_{G}.json','w'),ensure_ascii=False)
        open(f'/tmp/pre_{G}.md','w').write(open('PROMPT.md').read().replace('GROUP.json',f'group_{G}.json').replace('work_GROUP',f'work_{G}'))
        open(f'work_{G}/build.py','w').write(f'''import json
exec(open('/home/user/zg-pre/work_{G}/out.py').read())
g=json.load(open('/home/user/zg-pre/group_{G}.json'))
need=[c for v in g.values() for c in v['cells']]
miss=[c for c in need if c not in R]; extra=[c for c in R if c not in need]
assert not miss and not extra,('缺',miss[:10],'多',extra[:10])
for k,v in R.items():
    assert isinstance(v.get('c'),str) and len(v['c'])<=1,(k,v)
json.dump(R,open('/home/user/zg-pre/res_{G}.json','w'),ensure_ascii=False,indent=0)
print('ok',len(R),'格 unsure',sum(bool(v.get('unsure')) for v in R.values()),'空',sum(v['c']=='' for v in R.values()))
''')
        open(f'work_{G}/out.py','w').write('R={}\n')
print(sorted(bypage))

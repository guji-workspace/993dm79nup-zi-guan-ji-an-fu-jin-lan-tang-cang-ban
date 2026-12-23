import json,glob,sys
def norm_segs(segs):
    out=[]
    for s in segs:
        s=json.loads(json.dumps(s))
        if s['type']=='jiazhu' and s['b']['n']==0:   # 只有右行＝单行小注
            s={'type':'solo','n':s['a']['n'],'bounds':s['a']['bounds']}
        if s['type']=='jiazhu' and s['a']['n']==0:
            s={'type':'solo','n':s['b']['n'],'bounds':s['b']['bounds']}
        if out and out[-1]['type']==s['type'] and s['type'] in ('char','solo') and s['n']>0 and out[-1]['n']>0:
            p=out[-1]; mid=(p['bounds'][-1]+s['bounds'][0])/2
            p['bounds']=p['bounds'][:-1]+[mid]+s['bounds'][1:]; p['n']+=s['n']; continue
        if s.get('n',1)==0 and s['type']!='jiazhu': continue
        out.append(s)
    return out
def load(route):
    M={}
    for f in sorted(glob.glob(f'/home/user/zg-acc/marks_{route}[0-9][0-9].json')): M.update(json.load(open(f)))
    for k,v in M.items():
        v['segments']=norm_segs(v['segments'])
        if not v['segments'] and not v['unsure']: v['unsure']=True; v['note']=(v.get('note') or '')+' 空列'
    return M
if __name__=='__main__':
    r=sys.argv[1]; M=load(r); json.dump(M,open(f'/home/user/zg-acc/marks_{r}_all.json','w'),ensure_ascii=False); print(r,len(M))

# 两遍：先选格，再逐页裁图，最后拼图（避免反复读整页图）
import json,glob,random,collections,sys,os
from PIL import Image,ImageDraw,ImageFont
vol=sys.argv[1]; NG=int(sys.argv[2]); K=int(sys.argv[3]); out=f'/tmp/aipre/r2_{vol}'; os.makedirs(out,exist_ok=True)
random.seed(23)
F=ImageFont.truetype('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',18)
P=f'/home/user/zg-sandbox/products/{vol}'
def iou(a,b):
    ix=max(0,min(a[2],b[2])-max(a[0],b[0])); iy=max(0,min(a[3],b[3])-max(a[1],b[1])); i=ix*iy
    return i/((a[2]-a[0])*(a[3]-a[1])+(b[2]-b[0])*(b[3]-b[1])-i+1e-9)
mc=collections.defaultdict(list)
MCF=f'/home/user/ai-team/domain/CV/A22/ZG字貫自由版式评估-2026-12-19/multichar/{vol}.jsonl'
for l in (open(MCF) if os.path.exists(MCF) else []):
    m=json.loads(l); mc[int(str(m['page']).split(':')[-1])].append(m['box'])
groups=collections.defaultdict(list); boxes={}; nmc=0
for f in sorted(glob.glob(f'{P}/char_decide/p*.json')):
    p=int(os.path.basename(f)[1:5])
    d=list(json.load(open(f)).values())[0]
    sh=list(json.load(open(f'{P}/cell_shrink/p{p:04d}.json')).values())[0]
    bx={c['id']:c['bbox_page'] for col in sh['columns'] for c in col['chars']}
    for col in d['columns']:
        for c in col.get('chars') or []:
            if c.get('admit') or not c.get('char') or c['id'] not in bx: continue
            if any(iou(bx[c['id']],b)>0.3 for b in mc[p]): nmc+=1; continue
            groups[c['char']].append(c['id']); boxes[c['id']]=bx[c['id']]
skip=set('一二三丶丨丿乙〇○')
order=[g for g in sorted(groups,key=lambda g:-len(groups[g])) if g not in skip][:NG]
sel={}
for ch in order:
    ids=groups[ch][:]; random.shuffle(ids); sel[ch]=sorted(ids[:K],key=lambda i:(int(i.split(':')[1]),i))
need=collections.defaultdict(list)
for ch,ids in sel.items():
    for i in ids: need[int(i.split(':')[1])].append(i)
T=130; crops={}
for p in sorted(need):
    im=Image.open(f'/home/user/993dm79nup-zi-guan-ji-an-fu-jin-lan-tang-cang-ban/data_full/{vol[3:]}/{p}.png').convert('RGB'); W=im.width
    for cid in need[p]:
        x0,y0,x1,y1=boxes[cid]; X0,X1=W-1-x1,W-1-x0; m=8
        cr=im.crop((int(X0)-m,int(y0)-m,int(X1)+m,int(y1)+m)); cr.thumbnail((T-6,T-6)); crops[cid]=cr
man=[]
for gi,ch in enumerate(order):
    ids=sel[ch]; sheet=Image.new('RGB',(8*T,((len(ids)+7)//8)*(T+22)),'white'); dr=ImageDraw.Draw(sheet)
    for k,cid in enumerate(ids):
        r,c=divmod(k,8); ox=c*T+3; oy=r*(T+22); sheet.paste(crops[cid],(ox,oy)); dr.text((ox,oy+T-2),str(k+1),fill=(200,0,0),font=F)
    fn=f'{out}/g{gi:03d}.png'; sheet.save(fn); man.append({'sheet':fn,'pre':ch,'ids':ids,'n_group':len(groups[ch])})
json.dump(man,open(f'{out}/manifest.json','w'),ensure_ascii=False)
print(vol,len(order),'groups',sum(len(m['ids']) for m in man),'cells; pending',sum(len(v) for v in groups.values()),'distinct',len(groups),'multichar excluded',nmc)

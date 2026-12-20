# 选格：按库首选字分组，取前 NG 组、每组至多 K 格，拼 8x5 对照图
import json,glob,random,collections,sys,os
from PIL import Image,ImageDraw,ImageFont
vol=sys.argv[1]; NG=int(sys.argv[2]); K=int(sys.argv[3]); out=f'/tmp/aipre/{vol}'; os.makedirs(out,exist_ok=True)
random.seed(11)
F=ImageFont.truetype('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',18)
P=f'/home/user/zg-sandbox/products/{vol}'
groups=collections.defaultdict(list); boxes={}
for f in sorted(glob.glob(f'{P}/char_decide/p*.json')):
    p=int(os.path.basename(f)[1:5])
    d=list(json.load(open(f)).values())[0]
    sh=list(json.load(open(f'{P}/cell_shrink/p{p:04d}.json')).values())[0]
    bx={c['id']:c['bbox_page'] for col in sh['columns'] for c in col['chars']}
    for col in d['columns']:
        for c in col.get('chars') or []:
            if c.get('admit') or not c.get('char') or c['id'] not in bx: continue
            groups[c['char']].append(c['id']); boxes[c['id']]=bx[c['id']]
skip=set('一二三丶丨丿乙〇○')
order=[g for g in sorted(groups,key=lambda g:-len(groups[g])) if g not in skip][:NG]
imgs={}
def page(p):
    if p not in imgs:
        imgs.clear(); imgs[p]=Image.open(f'/home/user/993dm79nup-zi-guan-ji-an-fu-jin-lan-tang-cang-ban/data_full/{vol[3:]}/{p}.png').convert('RGB')
    return imgs[p]
T=130; man=[]
for gi,ch in enumerate(order):
    ids=groups[ch][:]; random.shuffle(ids); ids=sorted(ids[:K],key=lambda i:(int(i.split(':')[1]),i))
    sheet=Image.new('RGB',(8*T,((len(ids)+7)//8)*(T+22)),'white'); dr=ImageDraw.Draw(sheet)
    for k,cid in enumerate(ids):
        p=int(cid.split(':')[1]); im=page(p); W=im.width
        x0,y0,x1,y1=boxes[cid]; X0,X1=W-1-x1,W-1-x0; m=8
        cr=im.crop((int(X0)-m,int(y0)-m,int(X1)+m,int(y1)+m)); cr.thumbnail((T-6,T-6))
        r,c=divmod(k,8); ox=c*T+3; oy=r*(T+22)
        sheet.paste(cr,(ox,oy)); dr.text((ox,oy+T-2),str(k+1),fill=(200,0,0),font=F)
    fn=f'{out}/g{gi:03d}.png'; sheet.save(fn)
    man.append({'sheet':fn,'pre':ch,'ids':ids,'n_group':len(groups[ch])})
json.dump(man,open(f'{out}/manifest.json','w'),ensure_ascii=False)
print(len(order),'groups', sum(len(m['ids']) for m in man),'cells; total pending',sum(len(v) for v in groups.values()),'distinct',len(groups))

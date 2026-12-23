# 每列切图：红框＋格号（右侧标号），按 ~1100px 一段分图；出 groups 清单
import json,sys,os
from PIL import Image,ImageDraw,ImageFont
B='/home/user/993dm79nup-zi-guan-ji-an-fu-jin-lan-tang-cang-ban/data_full/01/'
P='/home/user/zg-sandbox/products/vol01/'; RS='/home/user/zg-pre/rs/row_segment/'
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',28) if os.path.exists('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf') else ImageFont.load_default()
pages=[int(x) for x in sys.argv[1].split(',')]
out={}
for p in pages:
    im=Image.open(B+f'{p}.png').convert('RGB'); W=im.width
    rs=json.load(open(RS+f'p{p:04d}.json'))['cells']['columns']
    cd=json.load(open(P+f'char_decide/p{p:04d}.json'))['char_decide']['columns']
    for col in cd:
        cn=col.get('col') if 'col' in col else None
        ids=[x['id'] for x in col['chars']]
        if not ids: continue
        cn=int(ids[0].split(':')[2])
        rc=[c for c in rs if c['col']==cn][0]['cells']
        boxes=[]
        for x in col['chars']:
            m=[c for c in rc if c['slot']==x['slot'] and (c['sub'] or None)==(x['sub'] or None)]
            if not m: print('miss',x['id']); continue
            q=m[0]['quad_page']; xs=[W-1-v[0] for v in q]; ys=[v[1] for v in q]
            boxes.append((x['id'],min(xs),min(ys),max(xs),max(ys),f"{x['slot']}{x['sub'] or ''}"))
        X0=int(min(b[1] for b in boxes))-50; X1=int(max(b[3] for b in boxes))+130
        Y0=int(min(b[2] for b in boxes))-40; Y1=int(max(b[4] for b in boxes))+40
        segs=[]; y=Y0
        while y<Y1:
            segs.append((y,min(y+1100,Y1))); y+=1000
        files=[]
        for i,(a,b_) in enumerate(segs):
            cr=im.crop((X0,a,X1,b_)); d=ImageDraw.Draw(cr)
            for (cid,x0,y0,x1,y1,lab) in boxes:
                if y1<a or y0>b_: continue
                d.rectangle((x0-X0,y0-a,x1-X0,y1-a),outline=(255,0,0),width=2)
                d.text((X1-X0-120 if lab[-1] not in 'ab' else (x1-X0+4 if lab.endswith('b') else X1-X0-60), (y0+y1)/2-a-14),lab,fill=(0,0,255),font=font)
            fn=f'p{p}_c{cn}_{i}.png'; cr.save('/home/user/zg-pre/img/'+fn); files.append({'file':fn,'y0':a,'y1':b_})
        out[f'{p}:{cn}']={'cells':[b[0] for b in boxes],'labels':[b[5] for b in boxes],'files':files}
json.dump(out,open(f'/home/user/zg-pre/cols_{sys.argv[2]}.json','w'),ensure_ascii=False,indent=0)
print(len(out),sum(len(v['cells']) for v in out.values()))

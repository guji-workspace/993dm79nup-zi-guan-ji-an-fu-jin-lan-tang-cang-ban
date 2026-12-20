import json, glob, os
from PIL import Image
DF='/home/user/993dm79nup-zi-guan-ji-an-fu-jin-lan-tang-cang-ban/data_full'
out=open('/home/user/993dm79nup-zi-guan-ji-an-fu-jin-lan-tang-cang-ban/经验/bench/bighead-bench-v1.jsonl','w')
tot=0
for d in sorted(glob.glob('/tmp/bench/pages/*/boxes.json')):
    b=json.load(open(d)); m=b['meta']
    w,h=Image.open(f"{DF}/{m['vol']}/{m['page']}.png").size
    assert w==m['W'], (d,w,m['W'])
    boxes=[]
    for it in sorted(b['items'],key=lambda i:(-i['raw_tl'][2],i['raw_tl'][1])):
        if it['kind']!='head': continue
        boxes.append({'box':it['box'],'kind':'head','char':it.get('char',''),
                      'src':'manual' if it.get('exact') else ('manual+snap' if it.get('raw') or it.get('added') else 'vlm+snap')})
    tot+=len(boxes)
    out.write(json.dumps({'page':f"vol{m['vol']}:{m['page']}",'image':f"data_full/{m['vol']}/{m['page']}.png",
        'img_sha1':m['sha1'],'size':[w,h],'n_heads':len(boxes),'boxes':boxes},ensure_ascii=False)+'\n')
out.close(); print(tot)

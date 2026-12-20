"""snap: VLM 范围 → 按墨贴边 → 原图右上原点框；出整页叠图与字头裁图表；写 pages/<pg>/boxes.json
   pages/<pg>/fix.json（可选）人工改：{"drop":[id..], "add":[{"col":k,"y0":..,"y1":..,"kind":"head","char":""}], "set":{id:{...}}}"""
import json, sys, os, glob, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from open_guji_cv.core.anchor import bbox_tl_to_tr
F=ImageFont.truetype('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',28)
DF='/home/user/993dm79nup-zi-guan-ji-an-fu-jin-lan-tang-cang-ban/data_full'
def comps(ink):
    k=cv2.morphologyEx(ink.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))
    n,lab,st,cen=cv2.connectedComponentsWithStats(k,8)
    return [(st[i],cen[i]) for i in range(1,n) if st[i][4]>=20 and not (st[i][2]<=12 and st[i][3]>=60) and not (st[i][3]<=12 and st[i][2]>=80)]
def snap(cs, y0, y1, x0=None, x1=None):
    sel=[s for s,c in cs if min(y1,s[1]+s[3])-max(y0,s[1])>=0.5*s[3] and (x0 is None or min(x1,s[0]+s[2])-max(x0,s[0])>=0.5*s[2])]
    if not sel: return None
    a=np.array([[s[0],s[1],s[0]+s[2]-1,s[1]+s[3]-1] for s in sel])
    return [int(a[:,0].min()),int(a[:,1].min()),int(a[:,2].max()),int(a[:,3].max())]
def to_raw(meta,c,box,mx,my):
    off=np.array(c['off']); ym=(box[1]+box[3])//2; dx=int(off[min(ym,len(off)-1)])+c['xa']
    tl=[box[0]+dx,box[1]+c['y0'],box[2]+dx,box[3]+c['y0']]
    if mx is None: r=tl
    else:
        pts=[(tl[0],tl[1]),(tl[2],tl[1]),(tl[0],tl[3]),(tl[2],tl[3])]
        rx=[float(mx[int(y),int(x)]) for x,y in pts]; ry=[float(my[int(y),int(x)]) for x,y in pts]
        r=[round(min(rx)),round(min(ry)),round(max(rx)),round(max(ry))]
    return r, [int(v) for v in bbox_tl_to_tr(r,meta['W'])]
_G={}
def raw_snap(meta,r):
    k=(meta['vol'],meta['page'])
    if k not in _G: _G[k]=cv2.imread(f"{DF}/{meta['vol']}/{meta['page']}.png",cv2.IMREAD_GRAYSCALE)
    x0,y0,x1,y1=r; m=30; g=_G[k][y0-m:y1+m,x0-m:x1+m]
    _,b=cv2.threshold(g,0,255,cv2.THRESH_BINARY_INV+cv2.THRESH_OTSU)
    cs=comps(b>0); bb=snap(cs,m,m+y1-y0,m,m+x1-x0)
    return [bb[0]+x0-m,bb[1]+y0-m,bb[2]+x0-m,bb[3]+y0-m]
def page(d):
    meta=json.load(open(f'{d}/meta.json')); fix=json.load(open(f'{d}/fix.json')) if os.path.exists(f'{d}/fix.json') else {}
    mx=np.load(f'{d}/mx.npy') if os.path.exists(f'{d}/mx.npy') else None; my=np.load(f'{d}/my.npy') if mx is not None else None
    items=[]
    for c in meta['cols']:
        k=c['col']; vj=f'{d}/c{k}_vlm.json'
        if not os.path.exists(vj): continue
        v=json.load(open(vj)); cs=comps(np.load(f'{d}/c{k}_ink.npy'))
        for e in v['heads']: items.append(dict(col=k,kind='head',char=e['char'],y0=e['y_top'],y1=e['y_bottom']))
        for e in (v['rings'] if fix.get('rings') else []): items.append(dict(col=k,kind='ring',char=e['char'],y0=e['y_top'],y1=e['y_bottom'],x0=e['x_left'],x1=e['x_right']))
    items=[i for i in items if i['kind']=='head']+[i for i in items if i['kind']!='head']
    for a in fix.get('add',[]):
        a=dict(a); c=next(c for c in meta['cols'] if c['col']==a['col'])
        if 'ry0' in a: a['y0']=a.pop('ry0')-c['y0']; a['y1']=a.pop('ry1')-c['y0']
        a.setdefault('kind','head'); a.setdefault('char',''); a['added']=True; items.append(a)
    out=[]
    for i,it in enumerate(items):
        it['id']=i+1 if it['kind']=='head' else 1000+i
    items=[it for it in items if it['id'] not in fix.get('drop',[]) and (not fix.get('keep') or it['id'] in fix['keep'] or it.get('added'))]
    cache={}
    for it in items:
        it.update(fix.get('set',{}).get(str(it['id']),{}))
        c=next(c for c in meta['cols'] if c['col']==it['col'])
        if 'ry0' in it: it['y0']=it.pop('ry0')-c['y0']; it['y1']=it.pop('ry1')-c['y0']
        if it['col'] not in cache: cache[it['col']]=comps(np.load(f"{d}/c{it['col']}_ink.npy"))
        if it.get('raw'):
            it['raw_tl']=list(it['raw']) if it.get('exact') else raw_snap(meta,it['raw']); it['box']=[int(v) for v in bbox_tl_to_tr(it['raw_tl'],meta['W'])]
            it['box_col']=None; out.append(it); continue
        if it.get('box_col'): b=it['box_col']
        else: b=snap(cache[it['col']],it['y0'],it['y1'],it.get('x0'),it.get('x1'))
        if b is None: continue
        it['box_col']=b; it['raw_tl'],it['box']=to_raw(meta,c,b,mx,my); out.append(it)
    json.dump(dict(meta={k:meta[k] for k in ('vol','page','sha1','W','H')},items=out),open(f'{d}/boxes.json','w'),ensure_ascii=False)
    img=Image.open(f"{DF}/{meta['vol']}/{meta['page']}.png").convert('RGB')
    # 1) 整页叠图（0.4 倍）
    s=0.4; ov=img.resize((int(img.width*s),int(img.height*s))); dr=ImageDraw.Draw(ov)
    for it in out:
        x0,y0,x1,y1=[v*s for v in it['raw_tl']]
        dr.rectangle([x0,y0,x1,y1],outline=(0,170,0) if it['kind']=='head' else (0,0,255),width=2)
        if it['kind']=='head': dr.text((x0+2,y0+1),str(it['id']),fill=(220,0,0),font=ImageFont.truetype('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',16))
    ov.save(f'{d}/overlay.jpg',quality=80)
    # 2) 字头裁图（1 倍，带 15px 边）
    heads=[it for it in out if it['kind']=='head']; tiles=[]
    for it in heads:
        x0,y0,x1,y1=it['raw_tl']; m=15
        t=img.crop((x0-m,y0-m,x1+m,y1+m)); tt=Image.new('RGB',(max(t.width,90),t.height+34),'white'); tt.paste(t,(0,34))
        dd=ImageDraw.Draw(tt); dd.rectangle([m,34+m,m+x1-x0,34+m+y1-y0],outline=(0,170,0),width=2)
        dd.text((2,2),f"{it['id']}{it['char']}",fill=(200,0,0),font=F); tiles.append(tt)
    if tiles:
        Wmax=1900; rows=[];cur=[];w=0
        for t in tiles:
            if cur and w+t.width>Wmax: rows.append(cur);cur=[];w=0
            cur.append(t); w+=t.width+8
        rows.append(cur); Hs=sum(max(t.height for t in r)+8 for r in rows)
        sh=Image.new('RGB',(Wmax,Hs),'white'); y=0
        for r in rows:
            x=0
            for t in r: sh.paste(t,(x,y)); x+=t.width+8
            y+=max(t.height for t in r)+8
        sh.save(f'{d}/heads.jpg',quality=85)
    return len(heads), len(out)-len(heads)
if __name__=='__main__':
    for a in sys.argv[1:]: print(a, page(f'/tmp/bench/pages/{a}'))

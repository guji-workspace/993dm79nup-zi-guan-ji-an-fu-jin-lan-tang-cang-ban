# 叠线裁决图：左＝产物格（大字红、a 绿、b 蓝、solo 紫），右＝盲标界线（A 橙、B 青）
import json,sys
from PIL import Image,ImageDraw
sys.path.insert(0,'/home/user/zg-acc/tools'); from norm import load
A=load('A'); B=load('B')
def img(key,out):
    p,c=map(int,key.split(':'))
    im=Image.open(f'/home/user/993dm79nup-zi-guan-ji-an-fu-jin-lan-tang-cang-ban/data_full/01/{p}.png').convert('RGB'); W=im.width
    cols=json.load(open(__import__('os').environ.get('RS','/home/user/zg-acc/rs')+f'/row_segment/p{p:04d}.json'))['cells']['columns']
    col=[x for x in cols if x['col']==c][0]['cells']
    xs=[W-1-v for x in col for v in (x['quad_page'][0][0],x['quad_page'][1][0],x['quad_page'][2][0],x['quad_page'][3][0])]
    ys=[v[1] for x in col for v in x['quad_page']]
    x0,x1=int(min(xs))-60,int(max(xs))+60; y0,y1=int(min(ys))-80,int(max(ys))+80
    L=im.crop((x0,y0,x1,y1)); R=L.copy(); d=ImageDraw.Draw(L)
    for x in col:
        q=[(W-1-a-x0,b-y0) for a,b in x['quad_page']]
        k=x.get('kind'); colr={'jiazhu_a':(0,170,0),'jiazhu_b':(0,0,255),'jiazhu_solo':(170,0,170)}.get(k,(255,0,0))
        d.polygon(q,outline=colr,width=4)
    d2=ImageDraw.Draw(R); w=R.width
    for M,colr,xa in [(A,(255,140,0),(0,w//2)),(B,(0,180,200),(w//2,w))]:
        if key not in M: continue
        for s in M[key]['segments']:
            rows=[s['a'],s['b']] if s['type']=='jiazhu' else [s]
            for i,r in enumerate(rows):
                for yv in r['bounds']:
                    xx=xa if s['type']!='jiazhu' else ((xa[0]+(xa[1]-xa[0])//2, xa[1]) if i==0 else (xa[0], xa[0]+(xa[1]-xa[0])//2))
                    d2.line([(xx[0],yv-y0),(xx[1],yv-y0)],fill=colr,width=4 if s['type']=='char' else 2)
    o=Image.new('RGB',(L.width*2+10,L.height),'white'); o.paste(L,(0,0)); o.paste(R,(L.width+10,0))
    s=min(1.0,1400/o.height); o=o.resize((int(o.width*s),int(o.height*s))); o.save(out,quality=85)
if __name__=='__main__':
    for k in sys.argv[1:]: img(k,f'/tmp/adj_{k.replace(":","_")}.jpg')

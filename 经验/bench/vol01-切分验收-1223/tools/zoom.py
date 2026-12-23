# 同一张图上画产物格界（红，左半）与 A 界线（橙，右半），截某 y 段，原尺寸
import json,sys
from PIL import Image,ImageDraw
sys.path.insert(0,'/home/user/zg-acc/tools'); from norm import load
A=load('A')
def z(key,ya,yb,out):
    p,c=map(int,key.split(':'))
    im=Image.open(f'/home/user/993dm79nup-zi-guan-ji-an-fu-jin-lan-tang-cang-ban/data_full/01/{p}.png').convert('RGB'); W=im.width
    col=[x for x in json.load(open(__import__('os').environ.get('RS','/home/user/zg-acc/rs')+f'/row_segment/p{p:04d}.json'))['cells']['columns'] if x['col']==c][0]['cells']
    xs=[W-1-v[0] for x in col for v in x['quad_page']]; x0,x1=int(min(xs))-20,int(max(xs))+20
    L=im.crop((x0,ya,x1,yb)); d=ImageDraw.Draw(L); w=L.width
    for x in col:
        for yv in (min(v[1] for v in x['quad_page']),max(v[1] for v in x['quad_page'])):
            d.line([(0,yv-ya),(w//2,yv-ya)],fill=(255,0,0),width=3)
    for s in A[key]['segments']:
        rows=[s['a'],s['b']] if s['type']=='jiazhu' else [s]
        for r in rows:
            for yv in r['bounds']: d.line([(w//2,yv-ya),(w,yv-ya)],fill=(255,140,0),width=3)
    L.save(out)
if __name__=='__main__':
    z(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4])

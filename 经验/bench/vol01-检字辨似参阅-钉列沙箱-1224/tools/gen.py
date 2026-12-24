# 生成盲标列图：按产物列框（column_trace，quad 坐标 x→W-1-x）裁列，左带 y 尺，分段 1000px 重叠 120
import json,sys,os
from PIL import Image,ImageDraw,ImageFont
PROD=sys.argv[1]; OUT=sys.argv[2]; pages=[int(x) for x in sys.argv[3].split(',')]
os.makedirs(OUT,exist_ok=True)
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',18) if os.path.exists('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf') else ImageFont.load_default()
idx={}
for p in pages:
    im=Image.open(f'/home/user/993dm79nup-zi-guan-ji-an-fu-jin-lan-tang-cang-ban/data_full/01/{p}.png').convert('RGB'); W,H=im.size
    d=json.load(open(f'{PROD}/column_trace/p{p:04d}.json'))
    for c in d['free_columns']['columns']:
        L=c['left'];R=c['right']
        xr=W-1-min(R); xl=W-1-max(L)   # image coords
        w=xr-xl; m=int(0.35*w)
        X0=max(0,int(xl-m)); X1=min(W,int(xr+m))
        y0=int(c.get('y0',0))-80; y1=int(c.get('y1',H))+80; y0=max(0,y0); y1=min(H,y1)
        files=[];panels=[]; y=y0; i=0
        while True:
            ye=min(y1,y+1000)
            crop=im.crop((X0,y,X1,ye))
            can=Image.new('RGB',(crop.size[0]+70,crop.size[1]),'white'); can.paste(crop,(70,0))
            dr=ImageDraw.Draw(can)
            for t in range((y//50)*50,ye+1,50):
                if t<y: continue
                yy=t-y; L_=20 if t%100==0 else 10
                dr.line([(70-L_,yy),(70,yy)],fill='black',width=2)
                if t%100==0: dr.text((0,max(0,yy-9)),str(t),fill='black',font=font)
            fn=f'p{p}_c{c["col"]}_{chr(97+i)}.png'; can.save(f'{OUT}/{fn}')
            files.append(fn); panels.append({'y0':y,'y1':ye}); i+=1
            if ye>=y1: break
            y=ye-120
        idx[f'{p}:{c["col"]}']=dict(files=files,panels=panels,box={'xl':X0,'xr':X1},page_size=[W,H],scale=1.0,dir=OUT)
json.dump(idx,open(f'{OUT}/index.json','w'),ensure_ascii=False)
print(len(idx))

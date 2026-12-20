import json,sys
from PIL import Image,ImageDraw,ImageFont
F=ImageFont.truetype('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',22)
for g in sys.argv[1:]:
    d=json.load(open(f'/tmp/aipre/vol10/{g}.json')); im=Image.open(d['sheet']).convert('RGB'); dr=ImageDraw.Draw(im); T=130
    for x in d['res']:
        k=x['i']-1; r,c=divmod(k,8); ox=c*T+3; oy=r*(T+22)
        lab={'ok':'✓','bad':'X','unsure':'?'}.get(x['verdict'],x['char'])
        dr.text((ox+40,oy+T-6),lab,fill=(0,0,220),font=F)
    im.save(f'/tmp/aipre/ann_{g}.jpg',quality=85)

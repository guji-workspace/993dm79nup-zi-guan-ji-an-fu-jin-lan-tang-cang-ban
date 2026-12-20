"""整页（正文框区域）加双向刻度尺送视觉模型，只标圈字 → pages/<pg>/rings_vlm.json（原图左上原点像素）"""
import json, sys, os, base64, cv2, numpy as np, anthropic
from concurrent.futures import ThreadPoolExecutor
client = anthropic.Anthropic(api_key=os.environ["GUJI_ANTHROPIC_API_KEY"])
PR='/home/user/zg-sandbox/products'; DF='/home/user/993dm79nup-zi-guan-ji-an-fu-jin-lan-tang-cang-ban/data_full'
PAD=60
PROMPT="""This is part of a page of a Qing-dynasty Chinese dictionary. Rulers on the top and left edges mark ABSOLUTE pixel coordinates of the original page (labels every 100 px, ticks every 50 px). Some small characters in the notes are enclosed in a thin circle or rounded rectangle (a RING mark, about the size of one small character). List EVERY ringed character in this image: its ring box x_left, y_top, x_right, y_bottom in the ruler's absolute coordinates, and the character inside if readable. Do not list characters without a ring. A small hollow circle "○" without a character inside is NOT a ring; skip it. Return only the JSON."""
SCHEMA={"type":"object","properties":{"rings":{"type":"array","items":{"type":"object","properties":{
 "x_left":{"type":"integer"},"y_top":{"type":"integer"},"x_right":{"type":"integer"},"y_bottom":{"type":"integer"},"char":{"type":"string"}},
 "required":["x_left","y_top","x_right","y_bottom","char"],"additionalProperties":False}}},"required":["rings"],"additionalProperties":False}
def ruled(img, X0, Y0, s):
    h,w=img.shape; o=np.full((h+PAD,w+PAD),255,np.uint8); o[PAD:,PAD:]=img
    for X in range((X0//50+1)*50, X0+int(w/s), 50):
        x=PAD+int((X-X0)*s); L=25 if X%100==0 else 12; cv2.line(o,(x,PAD-L),(x,PAD-1),0,2)
        if X%100==0: cv2.putText(o,str(X),(x-18,14),cv2.FONT_HERSHEY_SIMPLEX,0.4,0,1)
    for Y in range((Y0//50+1)*50, Y0+int(h/s), 50):
        y=PAD+int((Y-Y0)*s); L=25 if Y%100==0 else 12; cv2.line(o,(PAD-L,y),(PAD-1,y),0,2)
        if Y%100==0: cv2.putText(o,str(Y),(0,y-3),cv2.FONT_HERSHEY_SIMPLEX,0.4,0,1)
    return o
def call(img):
    data=base64.standard_b64encode(cv2.imencode('.png',img)[1].tobytes()).decode()
    r=client.beta.messages.create(model="claude-opus-5-5",max_tokens=16000,betas=["server-side-fallback-2026-07-01"],fallbacks="default",
        thinking={"type":"adaptive"},output_config={"effort":"high","format":{"type":"json_schema","schema":SCHEMA}},
        messages=[{"role":"user","content":[{"type":"image","source":{"type":"base64","media_type":"image/png","data":data}},{"type":"text","text":PROMPT}]}])
    if r.stop_reason!="end_turn": raise RuntimeError(r.stop_reason)
    return json.loads(next(b.text for b in r.content if b.type=="text"))["rings"]
def run(a):
    v,p=a.split(':'); p=int(p); out=f'/tmp/bench/pages/{v}_{p:03d}/rings_vlm.json'
    if os.path.exists(out): return a,'cached'
    lb=json.load(open(f'{PR}/vol{v}/block_detect/p{p:04d}.json'))['layout_blocks']
    W=lb['width']; b=lb['blocks'][0]['box']; X0,X1=int(W-1-b[2]),int(W-1-b[0]); Y0,Y1=int(b[1]),int(b[3])
    g=cv2.imread(f'{DF}/{v}/{p}.png',0)
    # 4 个象限，每块原尺寸缩到长边约 1400
    res=[]; xm=(X0+X1)//2; ym=(Y0+Y1)//2; ov=80
    for xa,xb in ((X0,xm+ov),(xm-ov,X1)):
        for ya,yb in ((Y0,ym+ov),(ym-ov,Y1)):
            crop=g[ya:yb,xa:xb]; s=min(1.0,1400/max(crop.shape)); sm=cv2.resize(crop,None,fx=s,fy=s,interpolation=cv2.INTER_AREA)
            for e in call(ruled(sm,xa,ya,s)):
                c=((e['x_left']+e['x_right'])/2,(e['y_top']+e['y_bottom'])/2)
                if any(abs((f['x_left']+f['x_right'])/2-c[0])<40 and abs((f['y_top']+f['y_bottom'])/2-c[1])<40 for f in res): continue
                res.append(e)
    json.dump(res,open(out,'w'),ensure_ascii=False); return a,len(res)
if __name__=='__main__':
    with ThreadPoolExecutor(6) as ex:
        for a,m in ex.map(run,sys.argv[1:]): print(a,m,flush=True)

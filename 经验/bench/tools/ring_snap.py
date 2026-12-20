import sys, json, numpy as np, cv2, os
from PIL import Image, ImageDraw
DF='/home/user/993dm79nup-zi-guan-ji-an-fu-jin-lan-tang-cang-ban/data_full'
def snap(g, e, HX=82, HY=95):
    cx,cy=(e['x_left']+e['x_right'])//2,(e['y_top']+e['y_bottom'])//2
    X0,Y0=max(0,cx-HX),max(0,cy-HY); c=g[Y0:cy+HY,X0:cx+HX]
    _,b=cv2.threshold(c,0,255,cv2.THRESH_BINARY_INV+cv2.THRESH_OTSU)
    n,lab,st,_=cv2.connectedComponentsWithStats(b,8)
    H,W=b.shape; sel=[st[i] for i in range(1,n) if st[i][4]>=12 and st[i][0]>0 and st[i][1]>0 and st[i][0]+st[i][2]<W and st[i][1]+st[i][3]<H]
    if not sel: return None, False
    def bb(ss):
        a=np.array([[x,y,x+w-1,y+h-1] for x,y,w,h,_ in ss]); return [int(a[:,0].min())+X0,int(a[:,1].min())+Y0,int(a[:,2].max())+X0,int(a[:,3].max())+Y0]
    ok=lambda b:(80<=b[2]-b[0]<=155 and 85<=b[3]-b[1]<=175)
    union=bb(sel)
    L=max(sel,key=lambda s:s[2]*s[3])
    if L[2]>=55 and L[3]>=55:
        lx0,ly0,lx1,ly1=L[0]-10,L[1]-10,L[0]+L[2]+10,L[1]+L[3]+10
        sel=[s for s in sel if lx0<=s[0]+s[2]/2<=lx1 and ly0<=s[1]+s[3]/2<=ly1 and s[0]>=lx0-15 and s[0]+s[2]<=lx1+15 and s[1]>=ly0-15 and s[1]+s[3]<=ly1+15]
    tight=bb(sel)
    if ok(tight): return tight, True
    return union, ok(union)
def snap_old(g, e, M=25):
    x0,y0,x1,y1=e['x_left'],e['y_top'],e['x_right'],e['y_bottom']
    X0,Y0=max(0,x0-M),max(0,y0-M); c=g[Y0:y1+M,X0:x1+M]
    _,b=cv2.threshold(c,0,255,cv2.THRESH_BINARY_INV+cv2.THRESH_OTSU)
    b=cv2.morphologyEx(b,cv2.MORPH_CLOSE,np.ones((3,3),np.uint8))
    n,lab,st,cen=cv2.connectedComponentsWithStats(b,8)
    cx,cy=(x0+x1)/2-X0,(y0+y1)/2-Y0
    best=None
    for i in range(1,n):
        x,y,w,h,a=st[i]
        if not(55<=w<=190 and 55<=h<=210): continue
        if not(x<=cx<=x+w and y<=cy<=y+h): continue      # 圈要包住中心
        if best is None or w*h>best[2]*best[3]: best=st[i]
    if best is None: return None, False
    x,y,w,h,_=best
    return [int(X0+x),int(Y0+y),int(X0+x+w-1),int(Y0+y+h-1)], True
if __name__=='__main__':
    for a in sys.argv[1:]:
        v,p=a.split(':'); p=int(p); d=f'/tmp/bench/pages/{v}_{p:03d}'
        g=cv2.imread(f'{DF}/{v}/{p}.png',0); rs=json.load(open(f'{d}/rings_vlm.json'))
        fix=json.load(open(f'{d}/ringfix.json')) if os.path.exists(f'{d}/ringfix.json') else {}
        out=[]
        for k,e in enumerate(rs):
            if k+1 in fix.get('drop',[]): continue
            if str(k+1) in fix.get('set',{}):
                out.append(dict(id=k+1,raw=fix['set'][str(k+1)],snapped=True,manual=True,char=e['char'])); continue
            box,ok=snap(g,e)
            out.append(dict(id=k+1,raw=box or [e['x_left'],e['y_top'],e['x_right'],e['y_bottom']],snapped=ok,char=e['char']))
        for k,r in enumerate(fix.get('add',[])):
            out.append(dict(id=100+k,raw=r,snapped=True,manual=True,char=''))
        _,B=cv2.threshold(g,0,255,cv2.THRESH_BINARY_INV+cv2.THRESH_OTSU)
        for r in out:
            x0,y0,x1,y1=r['raw']; w,h=x1-x0+1,y1-y0+1; cw,ch=max(4,int(w*0.12)),max(4,int(h*0.1))
            cs=[B[y0:y0+ch,x0:x0+cw],B[y0:y0+ch,x1-cw+1:x1+1],B[y1-ch+1:y1+1,x0:x0+cw],B[y1-ch+1:y1+1,x1-cw+1:x1+1]]
            r['corner']=round(float(np.mean([c.mean()/255 for c in cs])),3)
            r['kind']=fix.get('kind',{}).get(str(r['id'])) or ('frame' if r['corner']>0.12 else 'ring')
        for r in out: r['approx']=r['id'] in fix.get('approx',[])
        json.dump(out,open(f'{d}/rings.json','w'),ensure_ascii=False)
        im=Image.open(f'{DF}/{v}/{p}.png').convert('RGB'); s=0.4; ov=im.resize((int(im.width*s),int(im.height*s))); dr=ImageDraw.Draw(ov)
        for r in out:
            x0,y0,x1,y1=[t*s for t in r['raw']]; dr.rectangle([x0,y0,x1,y1],outline=((0,0,255) if r['kind']=='ring' else (0,160,0)) if r['snapped'] else (255,0,255),width=2); dr.text((x0,y0-11),str(r['id']),fill=(255,0,0))
        ov.save(f'{d}/rings.jpg',quality=80); print(a,len(out),sum(not r['snapped'] for r in out))

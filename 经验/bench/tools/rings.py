"""圈字候选：原图上找「细线闭合、中间大空洞」的连通域 → pages/<pg>/rings.json + rings.jpg"""
import sys, json, numpy as np, cv2
from PIL import Image, ImageDraw
from open_guji_cv.impl.free.free_blocks import ink_mask, drop_specks
PR='/home/user/zg-sandbox/products'; DF='/home/user/993dm79nup-zi-guan-ji-an-fu-jin-lan-tang-cang-ban/data_full'
def find(v,p):
    lb=json.load(open(f'{PR}/vol{v}/block_detect/p{p:04d}.json'))['layout_blocks']
    W=lb['width']; b=lb['blocks'][0]['box']; X0,X1=int(W-1-b[2]),int(W-1-b[0]); Y0,Y1=int(b[1]),int(b[3])
    g=cv2.imread(f'{DF}/{v}/{p}.png',0)
    ink=drop_specks(ink_mask(g,51,0.72),15).astype(np.uint8)
    ink[:Y0]=0; ink[Y1:]=0; ink[:,:X0]=0; ink[:,X1:]=0
    k=cv2.morphologyEx(ink,cv2.MORPH_CLOSE,np.ones((3,3),np.uint8))
    n,lab,st,_=cv2.connectedComponentsWithStats(k,8)
    out=[]
    for i in range(1,n):
        x,y,w,h,a=st[i]
        if not (70<=w<=175 and 70<=h<=200 and 0.6<=w/h<=1.6): continue
        m=(lab[y:y+h,x:x+w]==i)
        bx,by=max(3,int(0.13*w)),max(3,int(0.13*h))
        cov=[m[:by].any(0).mean(), m[-by:].any(0).mean(), m[:,:bx].any(1).mean(), m[:,-bx:].any(1).mean()]
        inner=m[by:-by,bx:-bx]; 
        # 圈：四边都有墨、且边带与内部之间有一圈空（内框环带墨少）
        b2x,b2y=max(2,int(0.2*w)),max(2,int(0.2*h))
        ringband=np.zeros_like(m); ringband[:by]=1; ringband[-by:]=1; ringband[:,:bx]=1; ringband[:,-bx:]=1
        out_share=(m&ringband).sum()/max(1,m.sum())
        if min(cov)<0.5 or sorted(cov)[1]<0.6: continue
        out.append(dict(raw=[int(x),int(y),int(x+w-1),int(y+h-1)],cov=[round(c,2) for c in cov],edge_share=round(float(out_share),2)))
    return out,W
if __name__=='__main__':
    for a in sys.argv[1:]:
        v,p=a.split(':'); p=int(p); rs,W=find(v,p)
        d=f'/tmp/bench/pages/{v}_{p:03d}'
        json.dump(rs,open(f'{d}/rings.json','w'))
        im=Image.open(f'{DF}/{v}/{p}.png').convert('RGB'); s=0.4; ov=im.resize((int(im.width*s),int(im.height*s))); dr=ImageDraw.Draw(ov)
        for k,r in enumerate(rs):
            x0,y0,x1,y1=[t*s for t in r['raw']]; dr.rectangle([x0,y0,x1,y1],outline=(0,0,255),width=2); dr.text((x0,y0-10),str(k+1),fill=(255,0,0))
        ov.save(f'{d}/rings.jpg',quality=80); print(a,len(rs),flush=True)

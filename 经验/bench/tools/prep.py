"""prep: 每页每栏拉直的灰度列图 + 墨图 + 映射信息 → /tmp/bench/pages/<vol>_<p>/"""
import json, hashlib, sys, os, numpy as np, cv2
from types import SimpleNamespace
from open_guji_cv.impl.free.free_cells import seam_rows, column_span
from open_guji_cv.impl.free.free_rectify import warp_maps
from open_guji_cv.impl.free.free_blocks import drop_specks, ink_mask
PR='/home/user/zg-sandbox/products'; DF='/home/user/993dm79nup-zi-guan-ji-an-fu-jin-lan-tang-cang-ban/data_full'
def prep(vol, p):
    d=f'/tmp/bench/pages/{vol}_{p:03d}'; os.makedirs(d,exist_ok=True)
    fc=json.load(open(f'{PR}/vol{vol}/column_trace/p{p:04d}.json'))['free_columns']
    lb=json.load(open(f'{PR}/vol{vol}/block_detect/p{p:04d}.json'))['layout_blocks']
    raw=f'{DF}/{vol}/{p}.png'; sha=hashlib.sha1(open(raw,'rb').read()).hexdigest()
    g0=cv2.imread(raw,cv2.IMREAD_GRAYSCALE); W=fc['width']
    mx,my=warp_maps(lb['warp']) if lb.get('warp') else (None,None)
    gray=cv2.remap(g0,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE) if mx is not None else g0
    ink=drop_specks(ink_mask(gray,51,0.72),15)
    meta=dict(vol=vol,page=p,sha1=sha,W=W,H=fc['height'],cols=[])
    for c in fc['columns']:
        col=SimpleNamespace(**c); y0,y1=int(col.y0),int(col.y1)
        left,right=seam_rows(col,W); xa,xb=column_span(col,W)
        L=np.clip(left-xa-2,0,xb-xa-1); R=np.clip(right-xa+2,0,xb-xa-1); wc=int((R-L).max())+1
        gi=np.full((y1-y0,wc),255,np.uint8); ii=np.zeros((y1-y0,wc),bool)
        gs=gray[y0:y1,xa:xb]; is_=ink[y0:y1,xa:xb]
        for y in range(y1-y0):
            n=R[y]-L[y]+1; gi[y,:n]=gs[y,L[y]:R[y]+1]; ii[y,:n]=is_[y,L[y]:R[y]+1]
        k=c['col']; cv2.imwrite(f'{d}/c{k}.png',gi); np.save(f'{d}/c{k}_ink.npy',ii)
        meta['cols'].append(dict(col=k,block=c['block'],y0=y0,xa=xa,off=L.tolist(),wc=wc,h=y1-y0))
    if mx is not None:
        np.save(f'{d}/mx.npy',mx.astype(np.float32)); np.save(f'{d}/my.npy',my.astype(np.float32))
    json.dump(meta,open(f'{d}/meta.json','w'))
    return d
if __name__=='__main__':
    for a in sys.argv[1:]:
        v,p=a.split(':'); print(prep(v,int(p)), flush=True)

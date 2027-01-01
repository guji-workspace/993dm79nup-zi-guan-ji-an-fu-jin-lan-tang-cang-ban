import json,cv2,sys,numpy as np
R='/home/user/993dm79nup-zi-guan-ji-an-fu-jin-lan-tang-cang-ban/data_full/01/'
O='/home/user/zg-sandbox/products/vol01/cell_shrink/'; N='/home/user/zg-up/products/vol01/cell_shrink/'
def col(d,p,c):
    j=json.load(open(d+f'p{p:04d}.json'))
    for x in j['char_index']['columns']:
        if x['col']==c: return x['chars']
    return []
tiles=[]
for k in sys.argv[2].split(','):
    p,c,*cell=k.split(':'); p=int(p);c=int(c)
    pg=cv2.imread(R+f'{p}.png'); W=pg.shape[1]
    outs=[]
    for d,clr in ((O,(0,0,255)),(N,(0,170,0))):
        im=pg.copy(); cs=col(d,p,c)
        for ch in cs:
            x0,y0,x1,y1=ch['bbox_page']; t=(150,150,150) if ch['cell_type']=='empty' else clr
            cv2.rectangle(im,(int(W-x1),int(y0)),(int(W-x0),int(y1)),t,4)
        xs=[W-ch['bbox_page'][2] for ch in cs]+[W-ch['bbox_page'][0] for ch in cs] or [0,W]
        ys=[ch['bbox_page'][1] for ch in cs]+[ch['bbox_page'][3] for ch in cs]
        if cell:
            i=int(cell[0])-1; ys=[cs[max(0,i-1)]['bbox_page'][1], cs[min(len(cs)-1,i+1)]['bbox_page'][3]]
        X0=int(max(0,min(xs)-60));X1=int(min(W,max(xs)+60));Y0=int(max(0,min(ys)-60));Y1=int(max(ys)+60)
        outs.append(im[Y0:Y1,X0:X1])
    h=max(o.shape[0] for o in outs)
    t=np.hstack([cv2.copyMakeBorder(o,0,h-o.shape[0],0,10,cv2.BORDER_CONSTANT,value=(255,255,255)) for o in outs])
    s=float(sys.argv[3]) if len(sys.argv)>3 else 0.35
    t=cv2.resize(t,None,fx=s,fy=s,interpolation=cv2.INTER_AREA)
    lab=np.full((28,t.shape[1],3),255,np.uint8); cv2.putText(lab,k,(2,22),cv2.FONT_HERSHEY_SIMPLEX,0.7,(0,0,0),2)
    tiles.append(np.vstack([lab,t]))
H=max(t.shape[0] for t in tiles)
cv2.imwrite(sys.argv[1],np.hstack([cv2.copyMakeBorder(t,0,H-t.shape[0],0,14,cv2.BORDER_CONSTANT,value=(255,255,255)) for t in tiles]),[cv2.IMWRITE_JPEG_QUALITY,85])

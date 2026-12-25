import csv,json,cv2,sys,numpy as np
T='/home/user/ai-team/domain/CV/A22/漏切报警-1225/993dm79nup-字貫册1/报警列.tsv'
R='/home/user/993dm79nup-zi-guan-ji-an-fu-jin-lan-tang-cang-ban/data_full/01/'
P='/home/user/zg-sandbox/products/vol01/cell_shrink/'
rows=[r for r in csv.DictReader(open(T),delimiter='\t')]
keys=sys.argv[1].split(','); out=sys.argv[2]; sc=float(sys.argv[3]) if len(sys.argv)>3 else 0.5
tiles=[]
for k in keys:  # k = 页:列 , all flags in that column, or 页:列#n
    pc,_,n=k.partition('#'); p,c=map(int,pc.split(':'))
    fl=[r for r in rows if r['页:列']==pc]
    if n: fl=[fl[int(n)]]
    pg=cv2.imread(R+f'{p}.png'); W=pg.shape[1]
    d=json.load(open(P+f'p{p:04d}.json'))
    im=pg.copy()
    for col in d['char_index']['columns']:
        for ch in col['chars']:
            x0,y0,x1,y1=ch['bbox_page']; colr=(0,170,0) if col['col']==c else (200,160,0)
            cv2.rectangle(im,(int(W-x1),int(y0)),(int(W-x0),int(y1)),colr,2)
    for r in fl:
        x,y,w,h=[float(r[q]) for q in ('框x','框y','框w','框h')]
        cv2.rectangle(im,(int(x),int(y)),(int(x+w),int(y+h)),(0,0,255),3)
    for r in fl:
        x,y,w,h=[float(r[q]) for q in ('框x','框y','框w','框h')]
        m=160; t=im[max(0,int(y-m)):int(y+h+m),max(0,int(x-m)):int(x+w+m)]
        t=cv2.resize(t,None,fx=sc,fy=sc,interpolation=cv2.INTER_AREA)
        lab=np.full((30,max(t.shape[1],10),3),255,np.uint8); cv2.putText(lab,r['现址'].replace('（无格）','-'),(2,22),cv2.FONT_HERSHEY_SIMPLEX,0.6,(0,0,0),2)
        tiles.append(np.vstack([lab[:, :t.shape[1]] if lab.shape[1]>=t.shape[1] else lab,t]) if lab.shape[1]==t.shape[1] else np.vstack([lab[:,:t.shape[1]],t]))
# grid
per=int(sys.argv[4]) if len(sys.argv)>4 else 6
th=max(t.shape[0] for t in tiles); tw=max(t.shape[1] for t in tiles)
tiles=[cv2.copyMakeBorder(t,0,th-t.shape[0]+6,0,tw-t.shape[1]+6,cv2.BORDER_CONSTANT,value=(255,255,255)) for t in tiles]
rowsimg=[]
for i in range(0,len(tiles),per):
    g=tiles[i:i+per]; g+= [np.full_like(tiles[0],255)]*(per-len(g)); rowsimg.append(np.hstack(g))
cv2.imwrite(out,np.vstack(rowsimg),[cv2.IMWRITE_JPEG_QUALITY,85])

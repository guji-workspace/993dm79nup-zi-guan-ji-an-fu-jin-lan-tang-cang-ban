import csv,json,cv2,sys,numpy as np
T='/home/user/ai-team/domain/CV/A22/漏切报警-1225/993dm79nup-字貫册1/报警列.tsv'
R='/home/user/993dm79nup-zi-guan-ji-an-fu-jin-lan-tang-cang-ban/data_full/01/'
P='/home/user/zg-sandbox/products/vol01/cell_shrink/'
rows=[r for r in csv.DictReader(open(T),delimiter='\t')]
want=sys.argv[1].split(',') ; out=sys.argv[2]; sc=float(sys.argv[3])
strips=[]
for pc in want:
    p,c=map(int,pc.split(':'))
    pg=cv2.imread(R+f'{p}.png'); W=pg.shape[1]
    d=json.load(open(P+f'p{p:04d}.json'))
    col=[x for x in d['char_index']['columns'] if x['col']==c][0]
    bbs=[(ch['id'],ch['bbox_page']) for ch in col['chars']]
    xs=[W-b[2] for _,b in bbs]+[W-b[0] for _,b in bbs]
    fl=[r for r in rows if r['页:列']==pc]
    for r in fl: x=float(r['框x']);w=float(r['框w']); xs+= [x,x+w]
    X0=int(max(0,min(xs)-40));X1=int(min(W,max(xs)+40))
    im=pg.copy()
    for i,b in bbs:
        x0,y0,x1,y1=b; cv2.rectangle(im,(int(W-x1),int(y0)),(int(W-x0),int(y1)),(0,170,0),3)
        cv2.putText(im,i.split(':',3)[3],(int(W-x0)-5 if False else int(W-x1)+2,int(y0)+28),cv2.FONT_HERSHEY_SIMPLEX,1.0,(0,140,0),2)
    for r in fl:
        x,y,w,h=[float(r[k]) for k in ('框x','框y','框w','框h')]
        cv2.rectangle(im,(int(x),int(y)),(int(x+w),int(y+h)),(0,0,255),4)
    s=im[700:3700,X0:X1]
    s=cv2.resize(s,None,fx=sc,fy=sc,interpolation=cv2.INTER_AREA)
    lab=np.full((40,s.shape[1],3),255,np.uint8); cv2.putText(lab,pc,(3,30),cv2.FONT_HERSHEY_SIMPLEX,0.9,(0,0,0),2)
    strips.append(np.vstack([lab,s]))
h=max(x.shape[0] for x in strips)
strips=[cv2.copyMakeBorder(x,0,h-x.shape[0],0,12,cv2.BORDER_CONSTANT,value=(255,255,255)) for x in strips]
cv2.imwrite(out,np.hstack(strips),[cv2.IMWRITE_JPEG_QUALITY,85])

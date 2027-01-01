import sys,json,numpy as np
def aligned_pairs(cells, w):
    A=[c for c in cells if c['t']=='a']; B=[c for c in cells if c['t']=='b']
    out=[]
    for a in A:
        for b in B:
            ax0,ay0,ax1,ay1=a['box']; bx0,by0,bx1,by1=b['box']
            ov=min(ay1,by1)-max(ay0,by0); mh=min(ay1-ay0,by1-by0)
            if mh>0 and ov/mh>0.7: out.append((a,b,ax0-bx1,ov/max(ay1-ay0,by1-by0)))
    return out
if __name__=='__main__':
    p=int(sys.argv[1]); out=json.load(open(f'/home/user/zgwork/seg_{p}.json'))
    for col in out:
        w=col['x'][1]-col['x'][0]
        for a,b,gap,al in aligned_pairs(col['cells'],w):
            if gap<30: print(col['col'],'y',a['box'][1],'gap',gap,'al',round(al,2),'hA',a['box'][3]-a['box'][1],'hB',b['box'][3]-b['box'][1],'wA',a['box'][2]-a['box'][0],'wB',b['box'][2]-b['box'][0])

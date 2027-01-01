import cv2, numpy as np
RAW='/home/user/zg1raw/'
def load(p):
    im=cv2.imread(f'{RAW}{p}.png'); g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY)
    return im,g
def binarize(g):
    bg=cv2.medianBlur(cv2.resize(g,None,fx=0.125,fy=0.125),31); bg=cv2.resize(bg,(g.shape[1],g.shape[0]))
    n=cv2.divide(g,bg,scale=255)
    _,b=cv2.threshold(n,0,255,cv2.THRESH_BINARY_INV+cv2.THRESH_OTSU)
    return b,n
def _groups(xs,gap=3):
    grp=[]
    for c in xs:
        if grp and c-grp[-1][-1]<=gap: grp[-1].append(c)
        else: grp.append([c])
    return [(int(a[0]),int(a[-1])) for a in grp]
def lines(b):
    H,W=b.shape
    bh=cv2.dilate(b,np.ones((15,1),np.uint8))
    hk=cv2.morphologyEx(bh,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_RECT,(W//8,1)))
    bv=cv2.dilate(b,np.ones((1,15),np.uint8))
    vk=cv2.morphologyEx(bv,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_RECT,(1,H//8)))
    return hk,vk
def block(b):
    H,W=b.shape; hk,vk=lines(b)
    hr=_groups(np.where(hk.sum(1)>255*W*0.15)[0],8)
    tops=[r for r in hr if r[1]<H*0.4]; bots=[r for r in hr if r[0]>H*0.6]
    top=tops[-1][1] if tops else int(H*0.2); bot=bots[0][0] if bots else int(H*0.88)
    vc=vk[top:bot].sum(0)/255
    vl=_groups(np.where(vc>(bot-top)*0.4)[0],8)
    return top,bot,vl,hk,vk

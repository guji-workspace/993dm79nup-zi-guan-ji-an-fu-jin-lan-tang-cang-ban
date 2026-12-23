# 每页量「版框内侧细线」离块顶/块底多远，以及细线和正文之间有没有字压线（抬头字）——给 frame_pad 按页取值用
import json,sys,cv2,numpy as np
from open_guji_cv.impl.free.free_rectify import rectify_gray
from open_guji_cv.impl.free.free_blocks import ink_mask
from open_guji_cv.products.kinds.free_layout import LayoutBlocks
BASE='/home/user/zg-sandbox/products/vol01'   # pad=2 的正式产物
def measure(p):
    raw=cv2.imread(f'/home/user/993dm79nup-zi-guan-ji-an-fu-jin-lan-tang-cang-ban/data_full/01/{p}.png',0)
    lb=LayoutBlocks.model_validate(json.load(open(f'{BASE}/block_detect/p{p:04d}.json'))['layout_blocks'])
    g=rectify_gray(raw,lb.warp); b=[x for x in lb.blocks if x.kind=='text']
    if not b: return None
    x0,y0,x1,y1=map(int,b[0].box); ink=ink_mask(g,51,0.72)[y0:y1,x0:x1]
    cov=ink.mean(1)
    def edge(rows):  # rows: 自块边往里的行号序列；找 ≤90px 内最后一条覆盖≥0.25 的线带，返回线带里沿离块边的距离
        last=None
        for i,r in enumerate(rows[:90]):
            if cov[r]>=0.25: last=i
        return last
    top=edge(list(range(len(cov)))); bot=edge(list(range(len(cov)-1,-1,-1)))
    # 线带里沿到块边之间有没有「字」：线带以上（含）各列的墨是否超出线带外，粗看：线带外侧行里覆盖 0.02–0.25 的行数
    def crossing(t,rows):
        if t is None: return 0
        return int(sum(1 for r in rows[:t] if 0.03<cov[r]<0.25))
    return dict(page=p,top=top,bot=bot,top_cross=crossing(top,list(range(len(cov)))),bot_cross=crossing(bot,list(range(len(cov)-1,-1,-1))))
if __name__=='__main__':
    for p in map(int,sys.argv[1].split(',')):
        print(measure(p))

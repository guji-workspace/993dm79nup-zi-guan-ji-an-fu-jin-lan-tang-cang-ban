"""康熙殿本册01：檢字 86–150、辨似 151–172；8 列列距 192；奇数页版心在左。"""
import common, grid, run
common.RAW='/home/user/kxraw01/'
grid.PAIR_FIRST=True
grid.ANCHOR_RIGHT=lambda p: p%2==1
run.KIND_SPLIT=150
run.PROFILE={'jianzi':dict(ncols=8,pitch=192,Lfull=0.75,Lsmall=0.47,nozones=True),
             'bianshi':dict(ncols=8,pitch=192,Lfull=0.6,Lsmall=0.42)}

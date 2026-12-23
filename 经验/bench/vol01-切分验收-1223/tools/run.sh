#!/bin/bash
# 用法：run.sh <试切 yaml> <页,页…> [from=cell_cut]  —— 把试切 yaml 换进数据目录，跑到 cell_shrink，换回正式 yaml，出伪 row_segment 并打分
set -u; Y=$1; PG=$2; FROM=${3:-cell_cut}
D=/root/.guji-data/main/993dm79nup/books/vol01.yaml; BK=/home/user/993dm79nup-zi-guan-ji-an-fu-jin-lan-tang-cang-ban
cp "$Y" $D
cd $BK && PATH=/opt/guji-venv/bin:$PATH GUJI_WORKSPACE=$BK GUJI_ACTOR="ZG-字贯整理" GUJI_PRODUCTS_DIR=/home/user/zg-trial/products GUJI_AUTO_BACKFILL=0 \
  timeout 560 guji pipeline guji_default vol01 -w . --from $FROM --to cell_shrink --no-pack --force --pages "$PG" > /home/user/zg-trial/last.log 2>&1; echo "rc $?"
cp /home/user/zg-trial/vol01.formal.yaml $D
rm -rf /home/user/zg-trial/rs; mkdir -p /home/user/zg-trial/rs/row_segment
python3 $BK/经验/bench/vol10-盲标80列-1221/adapt.py /home/user/zg-trial/products/vol01 /home/user/zg-trial/rs/row_segment
cd /home/user/zg-acc && RS=/home/user/zg-trial/rs python3 tools/score.py "$PG"

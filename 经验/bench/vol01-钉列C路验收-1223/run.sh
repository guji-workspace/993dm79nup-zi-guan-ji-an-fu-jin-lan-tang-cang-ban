#!/bin/bash
set -u; D=/root/.guji-data/main/993dm79nup/books/vol01.yaml; BK=/home/user/993dm79nup-zi-guan-ji-an-fu-jin-lan-tang-cang-ban
cp /home/user/zg-pins/vol01.pins.yaml $D
cd $BK && PATH=/opt/guji-venv/bin:$PATH GUJI_WORKSPACE=$BK GUJI_ACTOR="ZG-字贯整理" GUJI_PRODUCTS_DIR=/home/user/zg-pins/products GUJI_VERDICTS_DIR=/home/user/zg-pins/verdicts GUJI_AUTO_BACKFILL=0 \
  timeout 560 guji pipeline guji_default vol01 -w . --from ${2:-cell_cut} --to cell_shrink --no-pack --force --pages "$1" > /home/user/zg-pins/last.log 2>&1; echo "rc $?"
cp /home/user/zg-trial/vol01.formal.yaml $D

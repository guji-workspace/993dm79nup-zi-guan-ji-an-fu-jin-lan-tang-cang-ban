#!/bin/bash
# usage: run.sh <arm> <override-json>
eval "$(python3 /home/user/guji-dev-secret/gsecrets.py export)" >/dev/null 2>&1
export GUJI_ACTOR="ZG-字贯整理" GUJI_AUTO_BACKFILL=0 GUJI_PRODUCTS_DIR=/home/user/zg-g1/$1 GUJI_AUTO_PACK=0
cd /home/user
/home/user/wt-bin/guji pipeline guji_default vol01 -w /home/user/993dm79nup-zi-guan-ji-an-fu-jin-lan-tang-cang-ban \
  --from read --to decide --pages 4-23,32-38 --force --no-pack --allow-cv-mismatch \
  --why "ZG 沙箱 g1 撤留回放（cv v0.12.29 含 A8），产物不入库" --override "$2" --jobs 2

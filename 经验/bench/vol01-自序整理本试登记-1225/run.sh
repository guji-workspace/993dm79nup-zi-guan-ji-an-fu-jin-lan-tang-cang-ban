#!/bin/bash
eval "$(python3 /home/user/guji-dev-secret/gsecrets.py export)" >/dev/null 2>&1
export GUJI_ACTOR="ZG-字贯整理" GUJI_AUTO_BACKFILL=0 GUJI_PRODUCTS_DIR=/home/user/zg-ref GUJI_AUTO_PACK=0 GUJI_DATA_SNAPSHOT=0
cd /home/user
/home/user/wt-bin/guji pipeline guji_default vol01 -w /home/user/993dm79nup-zi-guan-ji-an-fu-jin-lan-tang-cang-ban \
  --from align_ref --to decide --pages 4-13 --force --no-pack --allow-cv-mismatch \
  --why "ZG 沙箱：自序整理本试登记 4–13 页（cv v0.12.36），产物不入库" --override "$(cat /home/user/zg-ref/override.json)" --jobs 3

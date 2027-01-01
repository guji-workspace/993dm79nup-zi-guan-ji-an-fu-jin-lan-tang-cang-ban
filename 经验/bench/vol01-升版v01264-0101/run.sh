#!/bin/bash
eval "$(python3 /home/user/guji-dev-secret/gsecrets.py export)" >/dev/null 2>&1
export PYTHONPATH=/home/user/wt-cv:/home/user/wt-mgr PATH=/opt/guji-venv/bin:$PATH GUJI_ACTOR="ZG-字贯整理" GUJI_AUTO_BACKFILL=0 GUJI_AUTO_PACK=0 GUJI_DATA_SNAPSHOT=0 \
  GUJI_PRODUCTS_DIR=/home/user/zg-up/products GUJI_CACHE_DIR=/home/user/zg-up/cache GUJI_VERDICTS_DIR=/home/user/zg-up/verdicts
cd /home/user
/home/user/wt-bin/guji pipeline guji_default vol01 -w /home/user/993dm79nup-zi-guan-ji-an-fu-jin-lan-tang-cang-ban \
  --to decide --pages "${PAGES:-4-23,30-38,40-53}" --force --no-pack --allow-cv-mismatch \
  --why "ZG 册1 正式升版前沙箱（cv v0.12.64、manager 0.8.251），产物不入库" --override "$(cat /home/user/zg-up/override.json)" --jobs 3

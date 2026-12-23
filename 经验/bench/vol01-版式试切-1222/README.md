
## 12-23 切分合并版备用配置
- `vol01-合并版备用.yaml`：整册 `block_detect.banxin_pick: grid`（不再用 banxin_min 95）；`cell_cut.ocr_ruled: true`（只作用于标 ruled 的块：24–29、114–115）；9 列页（21、23、30–31、38）补 pitch 215（grid 下与原来逐位同列框）；113 不标 ruled。合并版发版后把 cv_version 改成那一版、拷到数据目录再正式切。
- 看图结论（会话自看，不算独立复核）：grid 36 页版心并块页 36 对；ocr_ruled 114、115 对，韵目 28 变好、24–27/29 不变；113 标 ruled 时 10 列里约 4 列大字被拆或并格，不标 ruled 大字对。
- `p113-本地钉单.json`：113 不标 ruled 时要丢的 31 格（界栏竖线碎格 25、空白处格梯 6），按 dev 2c8e1ada 的格 id 与 bbox（右上原点）记；正式切后 id 若变按 bbox 对。只存本地，不入中心库。

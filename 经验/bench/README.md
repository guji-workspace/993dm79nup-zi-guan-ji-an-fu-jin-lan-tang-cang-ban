# 大字头 bench（给 CV2 评估混排栏大字头规则用）

## p55-blocks-rule-classes.jsonl
册2 第55半叶（`data_full/02/55.png`）混排栏里，`segment_mixed` 看过的 101 个「高或宽」墨块，每块一行：

- `page`：`vol02:55`；`img_sha1`：原图 sha1
- `box`：原图像素，**右上原点** `[x0,y0,x1,y1]`（已从拉正图经 warp 反映射回原图）
- `col`、`col_img_box`：在第几栏、在该栏拉直列图里的框；`col_w` 列图宽
- `w_ratio`、`h_ratio`、`mid_off`：块宽/列宽、块高/列宽、块中心偏离列中线（/列宽）
- `rule`：现行规则（cv 0.11.30 + mixed_big_head_fix.patch）给的结论
- `truth`：人看原图定的类别
  - `head` 整个大字头；`head_part` 大字头的一部分（同一字头的几块共用 `head_id`）
  - `ring` 圈字（圈内小字）；`ring_part` 圈字的一部分
  - `note` 小注字；`mixed` 小注字与圈字粘成一块；`line` 框线、界线碎片

`p55-blocks-overlay.jpg`：块号叠在原图上（绿=现规则收为大字，红=拒）。

要点：101 块里 22 个字头被连通域拆成 2–3 块（共 49 块 head_part），整字头只有 8 块；
被「偏离中线」拒掉的 62 块里 25 块是字头的一半、18 块圈字、12 块小注。也就是说先按字把部件拼起来，再判大小与居中。

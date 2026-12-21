# 册10 无金标切分验收 · 第一轮（2026-12-21）

口径：guji-agent `1-新书启动/新书切分验收口径-无金标册.md`，工具 `templates/blind-cut/`。
- 抽样：`sample_cols.py --n 80 --seed 20261221 --min-jiazhu 60 --pages 6-140`（free 版式没有 row_segment，`adapt.py` 把 free_to_cells 的 quad_page 按 cell_shrink 留下的格拼成伪 row_segment）。80 列 / 63 页：plain 4、jiazhu 76。
- 盲标：4 个子代理各 20 列，只看 1 倍不叠线列图（`blind_col.py crop --panel-h 1000`），填 segments（a 右行、b 左行）。**未做标注员校准（<30 列），只能挑难例、不能当 col_exact 证据。**
- 产物：cv v0.12.2，cell_cut {flat_fix, end_line_w 0.45} + free_to_cells {flat_blank}（升版前 v0.11.37 结果同：agree 3）。
- 结果（`result2.json`）：agree 3、cut_diff 10、count_diff 36、seg_diff 26、skip 4（取样列落在版心/空白，本身是产物假列）、unsure 1。
- 粗分（`cls.py`／`tags.json`，叠线抽看 41:1、16:4、100:7、34:4、12:8、14:5 证实）：
  1. **假大字头**：2×2／2×3 小注字块被当成大字头一格（20 列，如 14:5 格16、56:2、43:8）。
  2. **漏大字头**（17 列）。
  3. **小注上下两字并一格**（61 处，如 12:8 的 3a「上平」10a「裕也」17a「謨臨」，34:4 a 行整行两两并）。
  4. **框顶／底线、标点、空白当格**：多出 173 格里 flat 11、tiny 19、blank 4，余为上面几类的副产（end_line_w 0.45 只消 7 格）。
  5. **列网错位／版心**：41:1（首列切到版心鱼尾上、b 行两字一格）、34:4、93:1、136:8、136:4、83:6。
- cut_diff 里 73:5、45:6、111:1、39:8、97:6、131:8 粗分 0 错，多半是盲标把字间空白的界线放在空白中间，产物没错，待叠线裁。
- 结论：远未过 1f 切分闸（col_exact 的 Wilson 下界 ≥0.95）；1–3 类是 free 版式 cell_cut 算法问题，书层参数解决不了，已交 CV2。

叠线图：`python3 ov.py <页:列>`（产物框：红 a、蓝 b、绿 solo、紫 大字）。

# 788 条 AI 确认撤回：备份与演练（12-24）

- 清单：ai-team domain/ZG/AI确认撤回788-2026-12-22.tsv（CV0 12-22 定撤；整格错 786＋确认错 24，去重 788）。分布：vol02 342、vol10 274，其余 vol03–09、11、12 各 13–27。**册1 一条没有。**
- 备份：`backup-788-rows.jsonl`，本机决定缓存里的 788 行原样（12-24 全是 level=ai，GM2 已写回）。
- 演练（manager 0.8.110，`python -m guji_manager.datastore.ruling_void --ws 993dm79nup --kind confirm --ids-file bNN --by … --reason …`，不加 --apply）：
  - 拆成 16 批（15 批×50＋38）；每批都 rc 0，text_decision 一侧 matched 50（末批 38），合计 788；events 一侧 0（12-12 起单字决定不在 events 里）；没有人裁命中，没有拒做（孤格闸没报）。12-22 一次 788 个 id 报 500 的问题不再出现。日志在 `演练/`。
- 能不能恢复：能。真删时 Worker 先把整行记进撤销留档 decision_void_log（v0.1.76 起，12-22 上线），返回 void_batch；用 `DecisionsClient.void_log(ws, void_batch=…)` 查、`restore(ws, void_batch=…, dry_run=False)` 放回（缺省演练）。另有本目录备份兜底。
- 真推要带 `--apply`，每批之后读回 matched＝deleted；各机本地缓存要 `guji decision pull 993dm79nup --full`。**真推前等用户点头（总管去问）。**

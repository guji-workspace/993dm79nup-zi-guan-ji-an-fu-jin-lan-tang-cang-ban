# 993dm79nup 字貫（清乾隆四十年吉安府金蘭堂藏板）

| | |
|---|---|
| book-index 条目 | [`993dm79nup`](https://www.kaiyuanguji.com/book-index?id=993dm79nup) |
| 作品 Work | `d59fxujvv3sx` |
| 底本 | （待填：馆藏、扫描来源、册数页数、sha1 见 book-index 条目） |
| 册 | （待填：册号与源件对应关系） |
| 工作区 id | `993dm79nup`（`workspace.yaml`，同 book ID） |
| 所属项目 | （待填） |

2026-12-19 开档（`guji start new`）。
仓根即工作区，`guji … -w <本仓克隆目录>`。册配置、语料、人裁等数据在中心库，不进本仓。
开书步骤见 guji-manager `doc/1-新书启动`。

## 新会话怎么起

1. 读 `开书进度.yaml`（当前状态）、`经验/README.md`（索引）、`经验/开书经验.md`（踩过的坑）。
2. 环境装配与令牌见 guji-manager `doc/00-总览/环境与令牌.md`；踩坑与做法见 guji-agent 的 `plugins/guji/knowledge/1-新书启动/`。
3. 从 `开书进度.yaml` 里第一个 `pending` 的步骤接着做，做完改状态再推。

## 目录

| 路径 | 内容 | git |
|---|---|---|
| `data_full/<册>/` | 原图 `<页>.png`，R2 取 | 不进 |
| `products/`、`output/`、`cache/`、`_packs/` | 产物、派生库 | 不进 |
| `reports/`、`perf/` | 报告、耗时（可重出） | 不进 |
| `开书进度.yaml` | 开书流程当前状态 | 进 |
| `layout_profile.yaml` | 版式档案 | 进 |
| `经验/` | 人写的经验：开书经验、决定记录、实验记录/、迭代经验（规范见 guji-agent 书仓目录规范） | 进 |
| `tools/` | 本书自带小工具（参校本清理、拆页等） | 进 |
| `experiments/` | 产物包页，`guji products pack` 自动生成，不手写 | 进 |

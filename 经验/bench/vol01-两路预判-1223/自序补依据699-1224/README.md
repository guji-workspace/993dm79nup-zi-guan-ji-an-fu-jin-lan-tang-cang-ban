# 自序 699 格补「整理本同字」依据（12-24，只空跑，没写）

起因：用户 12-24 13:44 PST 定「AI 只看图认字不算放行依据」（ai-team 通用/待审与裁定-现行口径.md）。cv#2929（拟随 v0.12.32）开 `char_decide.ai_pin_require_basis` 后，没有看图以外依据的 AI 钉退回待审。自序 798 格（批 A-993dm79nup-zixu798-ai-20261224）的事件只有 by/channel=vision/level/shape/v，开关一开会全退。

## 做法
- 798 格里，有登记同义异体伴字的 99 格不补。补什么依据都会被同义异体闸退，交用户点选（审阅页-1224/同义异体99）。
- 其余 699 格，每格追加一条 AI 级 confirm 事件，批 A-993dm79nup-zixu699-ref-20261224。字不变，payload 加：
  - `ref`＝整理本字
  - `ref_src`：整理本来源
  - `basis_note`：只核到字，核不了字形
  - `supersedes_batch`＝旧批
  - `basis` 照实写 vision
- 同级新事件盖旧事件（cv human_chars「同级新覆盖旧」）。
- **整理本来源**：维基文庫「字貫自序」全文。云端读不到维基文庫，用的是 newton.com.tw「字貫」条的转载，存在 ../自序-对照整理本.txt。
  - 逐字对齐（difflib），876 格里 807 格同字，798 格全在其内（ref_same.json）。
  - **只核到「是不是这个字」，核不了字形**：整理本把于、扵、爲等统一成於、為。
- 空跑：`python mk_basis.py`（不加 --apply）。cv#2929 的条件（payload.ref＝字）699/699 满足；manager v0.8.141 `ai_evidence` 699 格全判「整理本同字」。

## 推的条件
等 #2929 合并、事件格式定了再推。推前备份 decisions/vol01.jsonl，推后读回 699 条。之后在 v0.12.32 上打开开关回放，核对自序只退 99 格。

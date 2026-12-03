# 归档前逐文件裁定（26 个已修改文件 → 11 个内容不同）

**基准**：发布头 `34227f8`。**口径**：`git diff <发布头> -- <file>`，加 `--ignore-cr-at-eol`。
逐文件核过两遍（`git diff --numstat` 与独立字节比对；两者一致才写进表）。

## 0. 三个数的关系（先说清，免得对不上）

| 数 | 是什么 |
|---:|---|
| **26** | `git status --porcelain` 里状态码 ` M` 的**已跟踪**文件。未跟踪的 60 个 `??` 不在内 |
| **15** | 其中**只差行尾**（CRLF）：按上面口径规范化后**逐字节相同**，内容没变 |
| **11** | 剩下**内容真的不同**的 11 个 —— 就是本表 |

15 个 CRLF-only 的：`docs/budget-quality-scaling.md`、`docs/certificate-review-2026-11-12.md`、
`docs/finite-eps-lower-bound.md`、`docs/finite-rectangle-overlap.md`，以及 `results/` 下 11 个 JSON
（`direction_overlap_lower_bounds`、`finite_rectangle_lower_bounds`、`incumbent_provenance_audit`、
`rational_pivot_grid_smooth_B480_q1024_m1/m2/m4/m8`、`…q2048_m8`、`…q4096_m16`、`…q4096_m8`、
`rational_subdivision_sweep`）。**这 15 个不是本表对象**：它们与发布件内容相同，只是本机换行风格。

## 1. 十一个的裁定

| # | 文件 | 行数 | 改的是什么 | 裁定 | 依据 |
|---:|---|---|---|---|---|
| 1 | `budget_total_integer.py` | `90+ 16-` | 加 `--topk` 诊断接口（`MAX_TOPK=8`、`topk_cpu_s`、`TopKShortlistTests` 的接线）；并 `import single_core`、把环境记录改成 `single_core.record()` | **仅本地、不属交付** | `#3046` 的对照实验本身在 `STATUS.md` 里已被记为「数值层：该预算档无法分辨」，即**没有裁决**。更要紧的是它依赖 `single_core.py`（**从未进入任何一次提交**）⇒ 单独提交这两个 `.py` 会让发布件 `import` 一个不存在的模块，干净检出一跑就 ImportError |
| 2 | `budget_search_integer.py` | `10+ 3-` | 同上：`import single_core`、新增 `--allow-unverified-affinity`、去掉硬性的「单核+nice≥10」前置拒绝 | **仅本地、不属交付** | 同 #1 的 `single_core` 依赖。`--allow-unverified-affinity` 是为本机无 `sched_getaffinity` 场景开的旁路，发布件里保留「拒绝共享核运行」的硬前置更安全；两者不属同一决定 |
| 3 | `test_budget_total_integer.py` | `105+ 0-` | 纯新增 `TopKShortlistTests`（注释自述 "Wiring-only"） | **仅本地、不属交付** | 测的是 #1 引入的接口，接口不入发布 ⇒ 用例无对象；且它会为 `single_core` 凭空增依赖 |
| 4 | `rational_pivot_certificate.py` | `34+ 54-` | **两个相反的改动叠在一起**：⑴ 重新加回 spool 旁路（`certificate(..., spool_dir=…)` imported `certificate_spool`）；⑵ **删掉** `a65b4b5` 刚提交的 `stored_certificate()` 前置检查（那 919 s → 0.14 s 的红臂） | **已经过时** | `a65b4b5` 是取代它的提交。这个工作副本停在 `a65b4b5` **之前**的分支上，再叠了 spool 试验。若按本机内容入发布，等于**撤回**已发布的 `--verify` 前置检查并**重新引入** `STATUS.md` §发布边界第 4 条明确排除的 spool 旁路 |
| 5 | `test_rational_pivot_certificate.py` | `1+ 52-` | 删掉 `test_verify_input_is_checked_before_counting` 及其 4 个红臂（缺文件/不可解析/q 不符/源不符） | **已经过时** | 同 #4 的同一批：`a65b4b5` 加了这些用例，本机是那份提交之前的快照（`115e591` 时代的文件）。删掉它们等于丢掉「前置检查」的负控 |
| 6 | `STATUS.md` | `31+ 49-` | 标题退回 `2026-11-25`；**整节 `## 发布边界` 不存在**；却多了 `#3046 同配额对照`、`#3039 交回`、以及一条指向未提交 `docs/matched-budget-lever.md` 的链接 | **既过时、又含未发布内容 ⇒ 不入发布** | 它是一条**不同分支**上的 `STATUS.md`：丢了 2026-12-01 的 §发布边界（交付验收的定义），把读者送回「四条命令 + 本地文件链接」的旧状态（本片刚修掉的 404）。其中 `#3046` 那段的数值虽真，但结论是「无法分辨」，且其支撑文档/代码都未进树 |
| 7 | `docs/philosophy.md` | `26+ 4-` | 加 §九「2026-11-21 终局判定降级」；把 §七 标题改成「2026-09-30 记为三条达成（2026-11-21 降级）」 | **应入发布（未提交）** | 发布头里 `grep 2026-11-21` = **0 次**，即这次降级**从未进树**。而 `STATUS.md` §发布边界把 `:66`/`:89` 的旧判定标为「不追溯改写，就地可判」——**就地可判靠的正是这份 §九**。缺了它，读者看到「三条达成」却找不到降级记录，与 `STATUS.md` 的声明自相矛盾 |
| 8 | `FINDINGS.md` | `1+ 1-` | budget→quality 那一行改成 2026-11-26 的更正口径（「受测范围内无可外推斜率」、`q∞` 非平台值、去掉失效行号改为按小节名） | **应入发布（未提交）** | 这是 `1d9efcb` 改标题那次更正的**同一结论**在英文普查页的对应句；发布头仍是旧说法。`STATUS.md` §发布边界第 1 节已把「没有可外推的斜率」定为正式口径 ⇒ 普查页必须同口径 |
| 9 | `docs/findings.md` | `10+ 71-` | **是更旧的谱系，不是更新**：删掉了 `<a id="release-boundary">` 锚点与整节 `## Release boundary`，且把`q∞` 的 2026-11-26 谱线解释**改回**旧的「四点截距」措辞 | **已经过时（本表首版判错，此处更正）** | 2026-12-01 复核：发布头有锚点、本机**没有**；而 `README.md`、`STATUS.md`、`COMPLETION.md` **三个发布页都链** `docs/findings.md#release-boundary`。按本机内容入发布会**一下子打断这三条链**，并退回 `1d9efcb` 之前的措辞。本表初版写的「需拆分、夹带未审新叙述」是错的：它没有新叙述，它是被取代的旧稿。**真正该进发布的那句更正在 `FINDINGS.md`（#8），不在这里** |
| 10 | `README.md` | `2+ 3-` | 把 At a glance 的 release-boundary 条挤掉，换成较旧的 Compute scaling 条 + 旧的 `Status:`（`v1.0 milestone retained`） | **已经过时** | `34227f8` 的 README 已经有「Status: the delivery is complete」与本片加的验收指引；本机这份是**替换前的版本**。按它覆盖会撤掉 #3 修复 |
| 11 | `README.zh-CN.md` | `2+ 3-` | 同 #10 的中文对应 | **已经过时** | 同上。本机这份是 `34227f8` 之前的快照 |

## 2. 为什么不是「把这 11 个都提交」

三条理由，都对着具体文件：

1. **方向相反**（#4、#5、#10、#11）。它们不是「忘了提交的新东西」，而是**发布头的旧版本**。
   按本机内容覆盖，等于回退本片刚做完的修复，并撤回 `a65b4b5` 的前置检查。
2. **会拆掉发布件**（#1、#2、#3）。`#3046` 的代码依赖 `single_core.py`，而它从未进过任何提交。
   提交代码而不提交依赖，干净检出立刻 `ImportError`——这正是本轮反复修的同一类缺陷。
3. **会把发布面拉回旧谱系**（#6、#9）。#6 的 `STATUS.md` 整个丢了 §发布边界；#9 删掉了
   `#release-boundary` 锚点与那一节，打断三个发布页的链接。两者的共同点是「行数变动很大、
   看着像更新」，实际是被取代的旧稿——这一类比“旧主题回到新分支”更容易误判，因此单列。

**可入发布的是 #7、#8**（`docs/philosophy.md` 的 §九、`FINDINGS.md` 的口径更正）。这两条是
**已签结论的组成部分**，缺了它们 `STATUS.md` §发布边界的「就地可判」与「无外推斜率」两处声明
落不了地。**本表不执行提交**，等确认后再单独一片处理。

## 3. 其余独有文件的可恢复性

**未跟踪的 60 个 `??`** 分三类：

- **`local-evidence` 分支已覆盖的**（19 个文件）：`docs/finite-q-bias.md`、`docs/matched-budget-lever.md`、
  `docs/finite-m-term.md`、8 个 `results/*.json`、`results/seed_vs_topk_3046/`（5 个）、
  `.scratch/3001-b480-fulltrack/`（3 个）。远端可检出，`SHA256SUMS` 19/19 经监督者独立下载复核通过。
- **未覆盖、但我判定为非证据的**：`.scratch/` 下其余过程目录（`2941-inner`、`2959-thin-inner`、
  `2988-b480-inner`、`3046-ab`、`3187-saturation`、`t6xx_*`、`t7xx_*`、`4507`、`4563`、`4566`、`4578`、
  `supervisor-spool` 等）、`docs/m256-2918-prereg.md`、`docs/b480-inner-*.md`、`docs/sector-inner-bound.md`、
  `run_*.sh`、`single_core.py`、`certificate_spool.py`、`COMPLETION.draft.md`、
  `results/q4096_m32.time`（0 字节）。**依据**：它们是上面 §1 已裁定「仅本地/已过时」那条线的
  工作记录，结论要么已进树、要么在 `LOCAL_EVIDENCE.md` 写明不属交付。
- **本表新增的例外**：§1 的 #1–#3（`#3046` 的代码与用例）与 #7、#8 的未提交改动，**不在 `local-evidence` 里**。
  注意别被路径骗：`budget_total_integer.py` 等**这个 ref 里确实有**，但那是**发布版**
  （`grep MAX_TOPK` 为 0），不是本机带 `--topk` 的那一份。差别就是「路径命中」不等于
  「内容被保存」。它们现在只存在于本机工作副本。**这是本表要说的唯一缺口**——见 §4。

## 3b. 轨迹 / 日志

**不可恢复，且不属交付。** 实测：`.praxis2/`（31 MB，本片跑过的所有命令输出与 process 日志）
不被任何提交跟踪，也不在 `.gitignore` 里，而是被 `.praxis2/.gitignore:2` 的 `*` 自我排除——
所以连 `git status` 都不显示它。`local-evidence` 分支没有它，也不应该有：里面是
冗余的运行日志与临时导出，里面每一个决定性读数都已经以文本形式进了树（回执行、证据表、单测结果）。
**归档后它们随工作副本一起消失，不影响任何已发布结论的可复验性。**

## 4. 缺口与建议

`local-evidence` 分支建于本表之前，**没有覆盖 `#3046` 的本地版本**：

| 本机文件 | ref 里有同名路径吗 | ref 里保存的是 |
|---|---|---|
| `budget_total_integer.py`（`90+ 16-`） | 有 | **发布版**，无 `MAX_TOPK` |
| `budget_search_integer.py`（`10+ 3-`） | 有 | **发布版**，无 `single_core` |
| `test_budget_total_integer.py`（`105+ 0-`） | 有 | **发布版**，无 `TopKShortlistTests` |
| `single_core.py` | **没有** | — |
| `docs/seed-vs-topk-3046-prereg.md` | **没有** | — |
| `docs/findings.md`（`10+ 71-` 的草稿部分） | 有 | **发布版** |

→ **这六项现在只存在于本机工作副本，没有第二份。** 另需注意 #7/#8（`docs/philosophy.md` §九、
`FINDINGS.md` 更正）同理：ref 里的同名路径是发布版，**不含**本机那份未提交的改动。

建议：**把这几项也加进 `local-evidence` 分支**（仍不进 `master`），这样归档后「未进树的证据」全部可恢复。
本表**不擅自执行**：它改变的是可恢复面而不是交付面，但属于归档依据的一部分，值得你确认一句再做。

# 本地独有证据的可恢复副本

**这个 ref 不在 `master` 上，也不在发布件里。** 它是归档条件的一部分：`LOCAL_EVIDENCE.md`
点名的那批「仅本地、不属交付」文件，此前只存在于一台机器的磁盘上——没有 stash、没有备份、
没有第二份拷贝（2026-12-01 实测：全盘 `find` 只命中工作副本自己那一份）。这个 ref 是它们的
可恢复副本。

## 为什么要单独一个 ref

这些文件**不属于交付**（`LOCAL_EVIDENCE.md` 逐条说明了理由），所以不能进 `master`：那会把
结项时才明确排除的证据面重新带回发布件。但「不属于交付」不等于「可以丢」——`STATUS.md` 的若干
读数与 `COMPLETION.md` §研究边界的部分判断，引用链最终落在这些文件上。折中：放一个**不在默认分支**
的 ref，可检出、可校验、不影响读者拿到的 `master`。

## 里面有什么

| 路径 | 来源 | 为什么留 |
|---|---|---|
| `evidence/docs/finite-q-bias.md` | `docs/` | `q=4096/8192/16384` 三次同源运行与 `q` 项误差下界 |
| `evidence/docs/matched-budget-lever.md` | `docs/` | 等 wall-clock 下 `q`/`m` 杠杆对照；§7 带 #3013 固定运动夹逼 |
| `evidence/docs/finite-m-term.md` | `docs/` | `m` 序列（32/64/128）及其预注册判据 |
| `evidence/results/*.json` | `results/` | 三份「仅本地」证书输入 + `q32768`/`q4096_m256`/`m32`/`m64`/`m16_fresh` |
| `evidence/results/seed_vs_topk_3046/` | `results/` | #3046 同配额对照的原始格与 `summary.json` |
| `evidence/scratch/3001-b480-fulltrack/` | `.scratch/` | #3013 固定运动夹逼的回执与两个检查脚本 |

**不含**：spool 打包件（`.tar.gz`）、`export-*` 导出目录、`t630_exec_feasibility/venv/`。
这三类在 `LOCAL_EVIDENCE.md` §2.4 已写明是工作副产物或一次性环境，不是证据。

## 第二个区：`pending/`（应入发布但尚未提交，与只在本机的证据）

`evidence/` 放的是“不属交付、但结论引用过”的东西。`pending/` 放的是另一类：
**本机工作副本里比发布件新、或发布件根本没有的文件**，共 8 个，与归档当时的本机文件
**逐字节相同**（8/8 实测）。逐条的来历、同名不同物的警告、与 `LOCAL_EVIDENCE_RECONCILIATION.md`
十一行裁定的对应，全在 **`pending/README.md`**；校验清单在 `SHA256SUMS-pending`。

只要 pending 区时（**校验在 `pending/` 里跑**，清单路径以它为根）：

```sh
git fetch origin local-evidence
mkdir -p /somewhere && git archive FETCH_HEAD pending | tar -x -C /somewhere
git show FETCH_HEAD:SHA256SUMS-pending > /somewhere/pending/SHA256SUMS-pending
cd /somewhere/pending && sha256sum -c SHA256SUMS-pending   # 8 行全 OK
```

**先说最危险的一条：**`pending/` 里多数文件名与 `master` 里**同名**，而内容是**本机版**
（发布版没有 `--topk`、没有 `single_core`、没有 §九 降级）。**路径存在 ≠ 内容被保存**：
只看到同名就断定可恢复，拿到的是发布版。逐条对照在 `pending/README.md` 的表里。

## 第三个区：`identity/`（恢复目录身份所需）

`.praxis2/` 里不是全部 31 MB 都要，而是这五件：

| 文件 | 为什么必需 |
|---|---|
| `identity/work.sqlite3` | `states` 的 `path='/'` 行是本目录的**任务列表**（task id `4613/4624/4628/4633/4636`），`sequence=4637` 是任务号水位 |
| `identity/trajectory.jsonl.gz` | 事件轨迹（28 MB → 8.6 MB gzip）：证明这些字节由本目录产出的单一持久顺序 |
| `identity/memory.json` | 本 agent 的备忘，恢复后能接着干 |
| `identity/processes.json`、`identity/children.json` | 归档时有无未结进程/子目录 |
| `identity/praxis2-gitignore` | `.praxis2/.gitignore` 原文，解释它为何不出现在 `git status` |

快照用 sqlite `backup()` 取，**不能直接 `cp` 那个 `.sqlite3`**：WAL 里已提交未检查点的行会
静默丢失（实测 `sequence` 4637→4635，少两个 task id）。复现脚本见 `.tmp/build_identity.sh`。

**其余 `.praxis2` 内容不属恢复必需：** `.praxis2/process/`（3.5 MB）是各命令的 stdout/stderr
与临时目录，每个决定性读数都已以文本进树，它既不能替代重跑，对“证明字节出自本目录”也不比
trajectory + work.sqlite3 更有力。

## 怎么拿回来

```sh
git fetch origin local-evidence             # 拿到那个 ref
git show FETCH_HEAD:MANIFEST.md             # 本文件
mkdir -p /somewhere
git archive FETCH_HEAD | tar -x -C /somewhere   # 全 ref，含交付件副本
cd /somewhere/evidence && sha256sum -c ../SHA256SUMS   # 逐文件校验
```

**注意 `cd /somewhere/evidence`：** `SHA256SUMS` 里的路径以 `evidence/` 为根（例如
`./docs/finite-q-bias.md`），所以校验要在 `evidence/` 里跑。在 `/somewhere` 根上跑会
一个都读不到（2026-12-01 实测的失败，已按此改正）。只想拿证据、不要交付件副本时：

```sh
mkdir -p /somewhere
# 只要 evidence/ 子树
git archive FETCH_HEAD evidence | tar -x -C /somewhere
git show FETCH_HEAD:SHA256SUMS > /somewhere/SHA256SUMS
cd /somewhere/evidence && sha256sum -c ../SHA256SUMS
```

`SHA256SUMS` 由下面这条命令在本 ref 里生成，不是手抄：

```sh
cd evidence && find . -type f -print0 | sort -z | xargs -0 sha256sum > ../SHA256SUMS
```

## 边界

这个 ref **不使任何东西变成交付件**。里面的正文若被引用，仍然按 `STATUS.md` §发布边界与
`LOCAL_EVIDENCE.md` 的分级来读——「仅本地」的意思是「没有随发布件分发」，不是「可信度更高」。
`pending/` 同理：里面有**该进 `master` 但尚未提交**的东西（`docs/philosophy.md` §九 降级、
`FINDINGS.md` 口径更正），也有**只该留本机**的东西（`#3046` 的 `--topk` 代码）。前者的正确归处是
一个单独的发布片，不是这个 ref；这个 ref 只负责它们在片落地前不会丢。
`identity/` 是运维记录，与交付的证据等级无关。

## 一个人能重跑什么

| 手上有 | 能重跑 | 不能重跑 |
|---|---|---|
| 只有 `master`（干净 clone） | 五条公开命令：下界、证书 `--verify`、23 项单测、两项独立检查 | 任何引用了“仅本地”证书与文档的东西 |
| `master` + `local-evidence` | 同上；还能读出 19 个 evidence 文件、8 个 pending 文件与 identity 记录 | 重算 `q8192/q16384/q4096_m128` 仍需自己跑 ~919 s 生成证书 |
| 本机工作副本 | 上述全部 + 直接跑 `#3046` 的 `--topk` 代码（需本地 `single_core.py`） + 用 `verify_pending.py` 验证归档副本与本机逐字节一致 | — |
| 只有这个 ref、没有本机目录 | 能验证“归档当时是什么”（`SHA256SUMS` / `SHA256SUMS-pending`）；不能验证“今天本机那份还是不是它” | 「与今天本机字节一致」这一句不可验，因为原件可能已不存在 |
本 ref 只解决可恢复性，不改变任何证据等级、读数或区间。

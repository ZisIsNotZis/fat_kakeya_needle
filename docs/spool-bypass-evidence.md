# 磁盘外排计数候选：归属判定与干净检出实测

这份文件是 [`docs/rational-pivot-certificate.md`](rational-pivot-certificate.md) 中
「可选磁盘外排计数候选」一节的**公开、可自行复核的证据**。该节记录的是一条**实验性旁路**，
不属于本交付可声称的能力；本文件把「为什么不属于」与「干净检出里到底跑得动什么」写成
任何人都能重跑的形式。

判定日期：2026-11-26（#3240）。**本文件不改任何证书读数、正式区间或证据等级。**

来源标注：§3 的干净检出表格与 §2 的命令于 2026-12-01 在提交 `2210a84` 上重跑；
§3 的三方等价表、§4 的缺口与 §5 的打包读数来自 #3240 的原始记录（同一提交的祖先代码）。

## 1. 判词

`certificate_spool.py` 与其 `--spool-dir` / `--spool-budget` 入口**从未进入任何一次提交**。
在干净检出里，该入口不是「悄悄退化」而是**响亮失败**；同一输入下它与内存路径给出**完全相同的
单元数 N**，因此它既不提供新的界，也不改变任何已签证书。

四条独立理由，每条都可单独成立：

1. **不改读数。** 同源同参数下与内存路径逐字段相等（§3 表格）；没有新的 N、新的分数、新的界。
2. **要服务的点从未跑成。** 它的目的是以磁盘换内存去跑 `m=256 / q=16612` 候选；该点至今
   没有证书，当前授权下不可达。
3. **平台与交付主环境相反。** 挂载识别只接受 Linux `ext4` / `xfs`；而本交付主环境是
   Windows / Python 3.14.10。实测 tmpfs 与 v9fs 均被拒绝（`spool filesystem refused`，退出码 2）。
4. **不在版本内，也没有已签物依赖它。** 见 §2 的四条命令。

## 2. 读者可自行复核的命令

全部在**检出根**执行（`--verify` 对 `source` 的拼写敏感，见 §4-2），只依赖 Python 标准库：

```sh
# ① 该模块从未进入任何一次提交（输出应为空）
git log --all --oneline -- certificate_spool.py

# ② 该模块不被任何提交跟踪（应为 rc=1 / "did not match"）
git ls-files --error-unmatch certificate_spool.py

# ③ 提交里的 CLI 根本没有这个入口（应为 0；grep 无匹配时自身 rc=1，不是失败）
git show HEAD:rational_pivot_certificate.py | grep -c spool

# ④ 干净检出里运行时的自我描述也不含它（应无输出）
python3 rational_pivot_certificate.py --help | grep spool
```

第 ③④ 条是关键：**提交里的 CLI 只有 `--seed --q --subdivisions --verify` 四个选项**，
因此那一节给出的命令在干净检出里必然以退出码 2 失败。

注意 ④ 只对**干净检出**成立。本机工作副本里 `rational_pivot_certificate.py` 有未提交的
` M`（`certificate_spool.py` 也未跟踪），所以那里的 `--help` 确实会多出两个选项。这不是
反例，而是这份文件存在的理由：**能在本机跑通的东西，不等于能从仓库复现的东西。**

## 3. 干净检出实测

从提交 `2210a84` 用 `git archive` 导出到空目录（431 个文件，无 `.git`），在导出根内实跑。
Linux WSL2、`python3 3.14.10`、24 核、约 15 GiB 内存。

导出目录里 `ls certificate_spool.py` → `No such file or directory`。下表的「文档那一节」
指 `rational-pivot-certificate.md` 里带 `--spool-dir` / `--spool-budget` 的那个命令块。

| 命令 | 结果 | rc | 墙钟 |
|---|---|---:|---:|
| `--seed 0 --q 4096 --subdivisions 16 --verify …q4096_m16.json` | `verified N=6013574, upper=3006787/8388608` | 0 | 72.89 s |
| `python3 -m unittest -v test_rational_pivot_certificate.py` | `Ran 13 tests … OK` | 0 | 1.27 s |
| `python3 certificate_review/independent_certificate_checks.py` | 100 次随机精确单元比对通过；3780 个圆弧角点；下界 `99201/262144` | 0 | 15.09 s |
| **文档那一节的 spool 命令** | `error: unrecognized arguments: --spool-dir … --spool-budget …` | **2** | — |

⇒ 「干净检出自己跑得起来的」正是正文那三条复验命令；**跑不了的**就是那节 spool 命令，
这是「入口在版本之外」的直接后果，不是随机故障。

**2026-12-01 重测（#4597，`git archive 115e591` 的 432 文件导出）**：上表记录本身保留不动，
但两处已变。⑴ 单测项数从 13 增到 **23**（`test_finite_rectangle_lower_bound.py` 5、
`test_direction_overlap_lower_bound.py` 4、`test_rational_pivot_certificate.py` 14），仍 `OK`；
上面 `--verify` 一行本机重测 65 s（上表 72.89 s 是旧宿主）。⑵ 本表没有记、但页上曾与上述命令
列在同一块的三条 `--verify` 命令（`q8192_m16`、`q16384_m16`、`q4096_m128`）**在干净检出里不可用**：
它们的目标证书 JSON 从未进入任何一次提交。改前实测：缺文件时每条先算完整个证书、再抛出
`FileNotFoundError`，三条合计 **919 s**；改后前置检查在 **46/54 ms** 内点名退出，不进入计算。
`STATUS.md` 的 `最小复现` 已把这三个点标为「仅本地」并从公开入口移出。

**同输入的等价性**（#3240 实测，同一源 `results/cert_source_grid_smooth_B480.json`，
SHA-256 `6cc4d700f3774e0c8566534a4b79393cd74d966ec0a3bf7ee4a5ff2d4fb664d1`，
seed 0）；内存路径与 spool 默认参数、以及极限参数（1 记录/2 路归并）三方 N **全部相等**：

| q | m | 内存路径 N | spool 默认 N | spool 极限 N | 三方相等 |
|---:|---:|---:|---:|---:|:--:|
| 32 | 1 | 524 | 524 | 524 | ✅ |
| 64 | 1 | 1840 | 1840 | 1840 | ✅ |
| 256 | 4 | 24898 | 24898 | 24898 | ✅ |

**负控（证明这等价不是「两条路都错在同一处」）**：同 q32/m1 若不做区间合并直接求和得
`7768`，合并后得 `524`，而产品值等于合并值 `524` 而非 `7768` ⇒ 合并这步确实在起作用。

**默认路径不受影响**：两文件在场时，同一 q1024/m8 点的默认路径 stdout 与干净检出
**逐字节相同**（`cmp` → 无差异）。所以「spool 在场」不会污染常规证书。

另一条本机实测：在工作副本（9p 挂载 + 未提交 CLI）里执行那节命令，参数**能**被接受，
但立刻以 `spool filesystem refused: 9p` 退出 2 —— 即旁路对磁盘类型的要求也是它在这些
环境里不可用的独立原因（§1 理由 3）。

## 4. 已知缺口（若将来要对外声称可用，先修这三条）

1. **1 B 预算的空流被接受**：`budget=1`、0 条记录 → `ACCEPTED, N=0`，同时报实分配 4,096 B。
   成因是已分配预算只在首个 run 之后检查，初始目录占用未计入。补丁
   `.scratch/3240-spool-attribution/supervisor-initial-allocation.patch` 在隔离副本上验证过
   （1 B/空流 → `REFUSED`；4,096 B/空流 → `ACCEPTED`），**但未应用到被跟踪文件**。
2. **`--verify` 对 `source` 字符串敏感**：证书把调用时的路径字符串写进 JSON，跨目录用绝对
   路径复核会 `certificate mismatch`；必须在检出根以相对路径调用。（HEAD 固有机能，非 spool 缺陷。）
3. **`q` 校验退出码不一致**：提交里的 CLI 抛 `ValueError`（traceback，rc=1）；带 spool 参数的
   工作副本走 `parser.error`（rc=2）。两者都拒绝，但门禁退出码不统一。

### 4.1 触发条件（一句话，以及今天为何不修）

**触发条件：发布面上新增或改动的任何一句话，只要能被读成「spool 旁路可以跑」，就必须先把上面三条
补完——判据是发布面（本仓 `docs/*.md` 与根 `README.md` / `README.zh-CN.md` / `FINDINGS.md` /
`STATUS.md`；`.scratch/` 与 `results/` 不在其内）里出现一处指向 spool 的肯定句。**

今天是否满足：**否**。在 `f4c402f` 上逐文件点数（发布面内命中 spool 的文件只有四个：
`STATUS.md` 4 处、`docs/findings.md` 2 处、`docs/rational-pivot-certificate.md` 8 处、本文件 27 处——最后这个数
包含本节自己的那段话，所以它随本节增长而增长，不是判据的一部分），
每一处要么是「不属于本交付 / 未进入任何一次提交 / 干净检出必然失败 / 不随仓库发布」，要么是上面
三条缺口本身、§3 的实测表或本文件的判词。`README.md`、`README.zh-CN.md`、`FINDINGS.md` 里
**一次也没有出现 spool 这个词**，所以今天没有任何一句可以把旁路读成可用。→ 现在不修。

复核命令（刻意不滤掉否定句：能不能滤掉，正是这句话是否成立的读法本身；一条会滤掉反例的 grep
不构成判据）：

```sh
# 发布面里提到 spool 的每一行，逐行读它是肯定句还是否定句。
# 用 grep -r 而不是 git grep：读者可能只有导出目录，没有 .git。
grep -rn -i 'spool' --include='*.md' README.md README.zh-CN.md FINDINGS.md STATUS.md docs/
```

在贴着该提交的干净导出里，这条命令的读数是：`STATUS.md` 4、`docs/findings.md` 2、
`docs/rational-pivot-certificate.md` 8、本文件（含本节自身）27，合计 41 行；
根 `README.md` / `README.zh-CN.md` / `FINDINGS.md` 三份各 0。

这条判据只覆盖「是否宣称可用」，不覆盖 §1 的四条归属理由：即使三条缺口全部修好，旁路仍然
不在版本内、要 Linux `ext4`/`xfs`、也不改变任何读数，所以修缺口本身不会让它变成可声称的能力。

## 5. 旁路的留存形态（不进版本）

- `certificate_spool.py` 仍以未跟踪文件形式留在工作副本：
  `sha256 = 4b361af3bd8d5bf989c1649f988a2fef674b56f583aa5495831996a0e2587357`。
- #3240 曾把「工作副本 CLI + 该模块 + 文档那一节」打成 `spool-deliverable.tar.gz`
  （1,280,531 B，SHA-256 `ae86388c3cf160718111d2797ceca28943f9562cba1f02910d38eabc7b04bc50`），
  在工作区之外的空 ext4 目录解包后按文档命令实跑得 `verified N=380868, upper=95217/262144`
  （rc=0）。即：**该形态自足可搬，但它不是本仓库的内容**，因此不可从 GitHub 复现。
- 更详细的原始记录（日志、补丁、隔离导出）留在 `.scratch/3240-spool-attribution/`，
  该目录**不随仓库发布**，只对本机读者可读。

## 6. 边界

本文件与它支撑的那一节**不改变**：正式区间 `0.23105663 ≤ f(0.005) ≤ 0.35843695`、
`STATUS.md` 的证据等级表、`results/` 下任何已签证书或分数。

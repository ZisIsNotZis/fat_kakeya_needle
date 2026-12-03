# pending/ —— 应入发布但尚未提交，与只在本机的证据

**这个目录不在 `master` 上。** 它存放两类东西，任何一类都**不是**已发布交付的一部分：

1. **`pending/code/`、`pending/docs/`** —— 本机工作副本里那些**内容比发布件新、或发布件里根本没有**的文件。
   它们要么是已签结论的组成部分（该进 `master`，但本片未提交），要么是本地版本的代码。
2. **`identity/`** —— 恢复这个目录身份所需的 harness 记录（见下）。

## 先说最危险的一条：**同名不同物**

`master` 里**已经有** `budget_total_integer.py`、`budget_search_integer.py`、
`test_budget_total_integer.py`、`docs/findings.md`、`docs/philosophy.md`、`FINDINGS.md`。

**那些是发布版。本目录里的不是。**

下一个人如果只看路径存在就断定「可恢复」，他会拿到发布版而以为自己拿到了本机版——
**这正是本轮反复修的同一类缺陷（路径命中 ≠ 内容被保存）**。所以：

| 想拿本机版，看这里 | 对应的本机原件 | 与 `master` 里同名文件的关系 |
|---|---|---|
| `pending/code/budget_total_integer.py` | `budget_total_integer.py` | 本机版多 `--topk`（`MAX_TOPK=8`）、`import single_core`；**发布版没有** |
| `pending/code/budget_search_integer.py` | `budget_search_integer.py` | 本机版多 `--allow-unverified-affinity`、`import single_core`；**发布版没有** |
| `pending/code/test_budget_total_integer.py` | `test_budget_total_integer.py` | 本机版多 `TopKShortlistTests`（105 行）；**发布版没有** |
| `pending/code/single_core.py` | `single_core.py` | **`master` 里根本没有这个文件**（任何提交都没有） |
| `pending/docs/docs-seed-vs-topk-3046-prereg.md` | `docs/seed-vs-topk-3046-prereg.md` | **`master` 里根本没有** |
| `pending/docs/FINDINGS-census.md` | `FINDINGS.md` | 本机版有 2026-11-26 口径更正；**发布版仍是旧说法** |
| `pending/docs/docs-philosophy.md` | `docs/philosophy.md` | 本机版有 §九「2026-11-21 降级」；**发布版 `grep 2026-11-21` = 0** |
| `pending/docs/docs-findings.md` | `docs/findings.md` | **本机版比发布版旧**：它删了 `#release-boundary` 锚点与整节。**不要**用它覆盖发布版（详见 `LOCAL_EVIDENCE_RECONCILIATION.md` 第 9 行） |

文件名加了 `docs-` / `-census` 前缀，是因为本机在大小写不敏感的挂载上，
`docs/findings.md` 与 `FINDINGS.md` 复制到同一目录会互相覆盖（实际发生过一次，已修正）。

## 字节一致性

本目录的文件是**直接 `cp` 出来的**，没有手工改写、没有换行转换。校验方式：

```sh
# 在有本机工作副本的机器上：逐文件比对 sha256
python3 .tmp/verify_pending.py   # 8/8 byte-identical（本机实测）

# 在任何地方（含无本机副本的机器）：校验归档里的副本没被动过。
# 清单路径以 pending/ 为根，所以要在 pending/ 里跑。
cd pending && sha256sum -c SHA256SUMS-pending   # 8 行全 OK（实测）
```

`SHA256SUMS-pending` 记录的是**归档时**的哈希，
所以「归档里的副本 == 归档时的本机文件」可验；「== 今天某台机器上的文件」不可验，
因为那份原件可能已经不存在了。

| 文件 | sha256（前 16 位） |
|---|---|
| `pending/code/budget_total_integer.py` | `4b1fc44aecddd731` |
| `pending/code/budget_search_integer.py` | `142e10af8256be60` |
| `pending/code/test_budget_total_integer.py` | `288b5b666f449c8e` |
| `pending/code/single_core.py` | `4fa198090b21bea8` |
| `pending/docs/docs-findings.md` | `73b8e61bb05d39ba` |
| `pending/docs/FINDINGS-census.md` | `a221d28e213f9b37` |
| `pending/docs/docs-philosophy.md` | `c2e9c60bb1c450b9` |
| `pending/docs/docs-seed-vs-topk-3046-prereg.md` | `0606de6764e588e6` |

完整 32 字节值见 `SHA256SUMS-pending`。

## identity/ —— 为什么它在这里

这些是 `.praxis2/` 里**恢复目录身份**所需的最小集合，不是全部。判据是「没有它，就无法证明
这些字节由这个目录产出、也无法把这个目录接回原来的任务线」：

| 文件 | 是什么 | 为什么必需 |
|---|---|---|
| `identity/work.sqlite3` | harness 工作库的一致快照（`states` / `outbox` / `sequence`） | `states` 的 `path='/'` 行存着**本目录的任务列表**（`4613, 4624, 4628, 4633, 4636`），`sequence=4637` 是任务号水位。这是「同一目录身份」的实质内容 |
| `identity/trajectory.jsonl.gz` | 事件轨迹（28 MB → 8.6 MB gzip） | 提供「这些字节曾经由这个目录产出」的**单一持久顺序**；也是 task id 与交付的对应 |
| `identity/memory.json` | 本 agent 的备忘（`archive-gate` 等） | 恢复后能接着干活，而不是从零重推已做过的判断 |
| `identity/processes.json`、`identity/children.json` | 进程表与子目录表 | 判断归档时有无未结进程/子目录 |
| `identity/praxis2-gitignore` | `.praxis2/.gitignore` 原文 | 解释为什么 `.praxis2` 不出现在 `git status`（它自我排除），否则下一个人会以为这些记录丢了 |

**快照方法**（可复现，见 `.tmp/build_identity.sh`）：把 `work.sqlite3` 连同 `-wal`/`-shm`
一起复制到临时目录，再用 sqlite 的 `backup()` 取一致快照。**直接 `cp` 那个 `.sqlite3`
会静默丢掉 WAL 里已提交但未检查点的行**——实测过一次，`sequence` 从 4637 掉到 4635，
少了两个 task id。这不影响任何发布结论，但会破坏「同一目录身份」的连续性。

## 其余 `.praxis2` 不属恢复必需

`.praxis2/process/`（3.5 MB，本次会话各命令的 stdout/stderr 与临时目录）**没进这个归档**：
里面是运行副产物，每一个决定性读数都已以文本进了树（`--verify` 回执、测试计数、
独立检查的条数）。它们对「重跑」没有价值，对「证明这些字节由本目录产出」也不比
`trajectory.jsonl` + `work.sqlite3` 更有力。放弃它们的可恢复性是有意的。

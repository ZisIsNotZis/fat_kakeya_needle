# 本地独有证据清单（结项审计，2026-12-01）

这份文件回答一个问题：**工作副本里有哪些东西承载了发布件里没有的证据？**
每条只有两种结局——**进树**（已提交，读者拿得到）或**明写「仅本地、不属交付」**（此表）。

判定基准：发布顶端 `4df59d0`（433 个文件）。下表用 `git ls-tree -r --name-only 4df59d0`
逐路径比对工作副本得出，不是手写估计。**本节纯文字，零计算，不改任何读数、区间或证据等级。**

## 1. 已经在树里、不属本清单

`results/` 已发布 327 个文件，其中含正式区间两端所依据的全部物证：`finite_rectangle_lower_bounds_20261112.json`、
`rational_pivot_grid_smooth_B480_q4096_m16.json`、`cert_source_grid_smooth_B480.json`、`incumbent_provenance_audit_20261112.json`、
以及 `rational_subdivision_sweep_20261112.json`。`STATUS.md` §发布边界与 `COMPLETION.md` 的三档结论全部落在这些文件上。
`docs/` 已发布 15 份。公开可复验的五条命令所需的源、证书与代码**全部在树内**。

## 2. 承载证据、但不在树里的本地文件

按证据类型分四组。数字为实测字节数，路径相对仓库根。

### 2.1 两份被发布页引用过的说明文档 —— 已改为「不给链接」

| 文件 | 字节 | 承载什么 | 处置 |
|---|---:|---|---|
| `docs/finite-q-bias.md` | 6,749 | `q=4096/8192/16384` 三次同源运行；`q` 项误差下界 `9.2554×10⁻⁴`（档的 12.9 倍） | **仅本地**。`STATUS.md` 与 `docs/rational-pivot-certificate.md` 曾把它当链接引用，2026-12-01 改为纯文字并说明原因 |
| `docs/matched-budget-lever.md` | 9,637 | 等 wall-clock 下 `q` / `m` 两个杠杆的对照（`(32768,16)` 494 s → `.357358133420`） | **仅本地**，同上。其 §7 另带一条 #3013 固定运动夹逼读数，回执同样未进树 |

选「改文字」而不选「提交这两份」，是因为第二份 §7 会把一条**发布件里没有的**固定运动夹逼结论带进树，
而支撑它的回执 `.scratch/3001-b480-fulltrack/RESULT.md` 也未提交；结项时扩这块证据面超出本轮授权。

### 2.2 三份「仅本地」证书 JSON（页上已标）

| 文件 | 字节 | 承载什么 | 处置 |
|---|---:|---|---|
| `results/rational_pivot_grid_smooth_B480_q8192_m16.json` | 319 | `--verify` 输入；`N=24012840` | **仅本地、不属交付**。未提交，故公开检出里对它的 `--verify` 必然失败（`a65b4b5` 已让它在计算前失败） |
| `results/rational_pivot_grid_smooth_B480_q16384_m16.json` | 320 | `N=95968736`，上界 `2999023/8388608` | **仅本地**，同上 |
| `results/rational_pivot_grid_smooth_B480_q4096_m128.json` | 319 | `N=5998458`，上界 `2999229/8388608` | **仅本地**，同上 |

选「标为仅本地」而非「发证」的理由已写在 `STATUS.md`：发证须先各自重算一遍才知道文件为真，约 919 s 计算，
与本片零计算冲突。

### 2.3 其余本地数值产物

| 文件 | 字节 | 说明 | 处置 |
|---|---:|---|---|
| `results/…_q32768_m16.json` | 325 | `191855187/536870912`；`COMPLETION.md` 已标「仅生成、未同点复跑」 | **仅本地、不属交付** |
| `results/…_q4096_m256.json` | 318 | #2918 的 `m=256` 点（`374837/1048576`），同点 CLI 复跑过 | **仅本地、不属交付**；`m=256/q=16612` 在 `STATUS.md` 明列为「未执行」 |
| `results/…_q4096_m32.json`、`…_m64.json` | 317 / 317 | #2848 的 `m` 序列中间点 | **仅本地、不属交付** |
| `results/…_q4096_m16_fresh.json` | 318 | #2848 的 (a) 控制：逐位复现签名值 | **仅本地**；等价性已由签名 JSON 在树内承担 |
| `results/seed_vs_topk_3046/` | 96,162（8 文件） | #3046 同配额对照的原始格与 `summary.json` | **仅本地、不属交付**；`STATUS.md` §当前交付范围把它记为「数值层该预算档无法分辨」 |
| `results/q4096_m128_verify.log` | 42 | 一次 `--verify` 的日志尾部 | **仅本地**；被 `.gitignore:31` 的 `*.log` 排除，且内容即已发布回执 |

以上各项的共同点：**结论若已进树，进的是数值与证据等级；若只在本机，就是这里的「仅本地」**。
没有一项被悄悄算作交付。

### 2.4 过程目录 `.scratch/` 与打包件

| 类别 | 文件数 | 字节 | 处置 |
|---|---:|---:|---|
| `.scratch/` 下未提交的过程记录（含 `2941-inner`、`2959-thin-inner`、`2988-b480-inner`、`3001-b480-fulltrack`、`3046-ab`、`3187-saturation`、`3240-spool-attribution` 等） | 440 | 2,147,765 | **仅本地、不属交付**。`.scratch/` 只提交过 `01-fat-kakeya-experiment` 的历史工单 |
| `.scratch/3240-spool-attribution/export-*/` | 863 | 12,822,123 | **仅本地**。是同一提交加/不加 spool 文件的两份 `git archive` 导出，用于三方等价表；判词本身已在树内 `docs/spool-bypass-evidence.md` |
| `.scratch/3240-spool-attribution/` 下三个 `.tar.gz`（含 `supervisor-spool-source.tar.gz`） | 3 | 2,592,373 | **仅本地**。`COMPLETION.md` 已明列「不发布该包」 |
| `.scratch/t630_exec_feasibility/venv/` | 5,101 | 209,734,245 | **不是证据**。一次性虚拟环境（numpy/scipy/shapely 二进制），与任何读数无关 |

## 3. 这张表怎么验

**第一条在「有本机文件的那个工作副本」里跑**（干净检出里这五个文件本来就不存在，跑出来是空表）；
**第二条在哪里跑都行**，它只查提交对象。

```sh
# 在工作副本根执行。清单写进仓内被忽略的 .tmp/——不在 /tmp，因为读者在 /tmp 里造的文件
# 重启就可能消失，而且写完不会出现在他正在看的这个仓里。.tmp/ 已被 .gitignore:28 排除。
mkdir -p .tmp && git ls-tree -r --name-only HEAD > .tmp/pub.txt
# 上表每一行都应「不在」pub.txt 里，且在本地存在
for f in docs/finite-q-bias.md docs/matched-budget-lever.md \
         results/rational_pivot_grid_smooth_B480_q8192_m16.json; do
  [ -e "$f" ] && ! grep -qx "$f" .tmp/pub.txt && echo "local-only: $f"
done
```

反向核对：上表文件**没有任何发布页把它们当作可点链接**。两条命令分别针对**当前发布头**（读者
拿到的那个提交）与引入本文件之前的审计基准；后者留在历史里，用来重现「修之前是什么样」。

```sh
# 在当前发布头应无输出（只查可能带链接的两页；不扫全树，否则会匹配到本文件自己的示例）
git grep -n 'finite-q-bias.md)' HEAD -- STATUS.md docs/rational-pivot-certificate.md
# 在审计基准 4df59d0 上应有一处输出——那正是被修的死链，可当作检出方法
git grep -n 'finite-q-bias.md)' 4df59d0 -- STATUS.md docs/rational-pivot-certificate.md
```

实测：`4df59d0` 下 `STATUS.md:82` 与 `docs/rational-pivot-certificate.md:88` 命中共两行；`HEAD` 下为空。

## 4. 这些本地文件靠什么活下来

**结论先说：** 上表 §2.1–§2.3 的文件，2026-12-01 之前只有一份拷贝——就在本机工作副本里。
没有 stash、没有备份、没有第二份（全工作区 `find` 只命中它自己）。`.gitignore` 不跟踪它们，
所以 `git gc`、误删、换机器，任何一个都会把它们一起带走。

现在有一个不在 `master` 上的 ref **`local-evidence`**，里面是这 19 个文件的副本（184 KB）
外加 `MANIFEST.md` 与 `SHA256SUMS`：

```sh
# 拿回来（只读）。逐行拷贝：先在任意克隆/空仓里检出该 ref，再归档
git fetch origin local-evidence
mkdir -p /somewhere
git archive FETCH_HEAD evidence | tar -x -C /somewhere
git show FETCH_HEAD:SHA256SUMS > /somewhere/SHA256SUMS
cd /somewhere/evidence && sha256sum -c ../SHA256SUMS    # 19/19 OK 才算拿对了
```

**为什么不直接进 `master`：** 进了就是把结项时才明确排除的证据面重新带回发布件，与本轮
的处置自相矛盾；所以它在另一个 ref 里，读者拿到的发布件不受影响。**它不改变任何证据等级**——
「仅本地」指的是没随发布件分发，不是可信度更高。完整步骤与生成方式见该 ref 的 `MANIFEST.md`。

**没进去的：** spool 打包件、`export-*` 导出目录、`t630_exec_feasibility/venv/`。这三类
在 §2.4 已写明是副产物或一次性环境，不是证据；放弃它们的可恢复性是有意的。

## 5. 一句话结论

承载证据的本地文件**共四组、约 114 KB**（§2.1–§2.3，以 `du -cb` 实测 114,149 字节），外加过程目录与导出件；
其中**能被读者复验的部分已全部进树**，其余在此明写为「仅本地、不属交付」。
过程目录里的 17 MB spool 材料与 210 MB 虚拟环境是工作副产物，不是证据。

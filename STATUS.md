# 当前状态（2026-11-12）

## 资源硬约束（用户09:31）

所有本地GPU依赖工作硬暂停，仅用户明确重新授权可恢复；GPU预约、排队、自动重试与定时唤醒均不得保留。本项目全树无GPU任务/PID/预约/待释放显存，唯一子reviewer已明确确认。CPU独立数学可继续，不作大型训练CPU替跑；不操作sys_gal或非本系统进程。

## 目标锚点

研究1×ε矩形针连续自由平移、旋转半周的扫掠面积下确界f(ε)。保留v3目标：可复现构造、预算→质量与严谨界，不用数值宣称真最优或渐近常数。目标历史见 `docs/philosophy.md`，结论见 `docs/findings.md`。

原始Θ(1/log(1/ε))的Keich文献前提及自由连续运动桥接见 `docs/continuous-motion-bridge.md`。允许角度回摆和中心远行；不由扫描推断，也不认证受限枢转族。本轮重取原PDF遇403，不冒称重新核验原文。

## 当前可交付结果

**`3141592653589/13596634733098 ≤ f(.005) ≤ 3006787/8388608`**，向外显示 **`[.23105663,.35843695]`**。

- 上界：固定正式ε=.005/K32预算网格源运动和q4096，细分旋转外包m16使严格上界从.38183391收紧6.1275%；不是运动优化。reviewer与root分别完整复验通过。见 `docs/rational-pivot-certificate.md`、`docs/certificate-review-2026-11-12.md`。
- 新下界：对**全体合格连续半转运动**，有限长矩形最大交叠+CS给 `f(ε)≥πε²/J(ε)≥π/[2log(1/ε)+3]`。BM证明任意平移交叠不超过中心重合值；角平分坐标精确积分给J；简洁式已作有理log外包认证。见 `docs/finite-rectangle-overlap.md` 及独立审查 `docs/finite-rectangle-overlap-review-2026-11-12.md`。未声称文献新颖性、锐常数或极限存在。
- 独立审查与检查：3098组精确中心交叠、500组平移、47组独立log夹逼通过；22项合并回归通过。有限测试不替代数学证明。
- 原v1外包本身面积≥.3784217834，说明旧差距不全是空间网格误差。此数仅为旧外包下界，非运动或f下界。旧证书和旧.22512335通用下界保留为有效但较弱证据。
- 精确中心交叠是Gram核：旋转平均/Jensen证明在“该核+加权CS”松弛中均匀方向已经最优。**本路线封口，不再扩方向网格、调方向权重或磨精确J的小数。**

## 当前交付范围

来源审计已完成。存档数值候选的配方使用 10+10 个控制量，正式 B480 证书源使用 6+6 个，对应不同运动。存档候选的扫掠面积仍只作数值估计，严格上界取自正式证书。三份源文件的 SHA-256、种子和控制布局见 [来源审计](results/incumbent_provenance_audit_20261112.json)。当前交付包含可复现构造、计算预算和有限宽度严格界。

真正突破当前下界须增加超出两两最大交叠+CS的全局几何信息；尚无经验证的新方法，不以增加算力替代缺失理论。旧有限扫描/预算数据不认证渐近常数、无限算力极限或全族最优。

## 发布边界

> 状态：2026-12-01（#4540）。**本节纯文字，零计算，不改任何读数、区间、证据等级或证书 JSON。**
> 英文对页见 [`docs/findings.md` 的 Release boundary 一节](docs/findings.md#release-boundary)；两处是同一套判断，改判须由新证明或新证书产生。

本节是交付验收的定义：哪些句子可以引用、哪些只能当数值、哪些明确没有做、哪些根本不在本交付里。

**不追溯改写的判定记录。** `docs/philosophy.md` 的 2026-09-29/09-30 终局判定（§六、§七）是目标史的判定记录，**不追溯改写**：其中 `:66`、`:89` 仍以「达成」形式写着 `q∞=0.3442` 与存档最优 `0.344088` 相符。在此声明其证据地位——该相符是同一受测配置内的数值接近，另一套存档构造的控制量为 10+10（正式网格 6+6）、发现与继承关系未定，**不能互相验证**；可引用的判据只有 §1 那条 `q∞`。那两处也保留「项目进入维护态」的 09-30 说法，其执行状态已被 `docs/philosophy.md` §八（2026-11-12 恢复研究）与本节取代。历史文本保留原样，只在此声明。

**1. 已证（可无条件引用，每句都指向树内的证明或回执）**

- **渐近阶。** 对不受限的连续自由运动（允许角度回摆、中心随 ε 远行），`f(ε) = Θ(1/log(1/ε))` 当 ε→0。上界用 Keich 1999 Lemma 1 的紧集加自由转场桥接，下界用方向矩形重叠 + Cauchy–Schwarz。→ [`docs/continuous-motion-bridge.md`](docs/continuous-motion-bridge.md)。
- **有限宽度区间。** `3141592653589/13596634733098 ≤ f(1/200) ≤ 3006787/8388608`，向外显示 `[0.23105663, 0.35843695]`。左端不依赖任何运动族或优化器；右端是一条具体运动的严格外包。**区间不证明最优。** 左端见 [`docs/finite-rectangle-overlap.md`](docs/finite-rectangle-overlap.md) §1–§6 与 [`results/finite_rectangle_lower_bounds_20261112.json`](results/finite_rectangle_lower_bounds_20261112.json)（`eps` 为 `"1/200"` 的项），独立审查 [`docs/finite-rectangle-overlap-review-2026-11-12.md`](docs/finite-rectangle-overlap-review-2026-11-12.md)；右端见 [`results/rational_pivot_grid_smooth_B480_q4096_m16.json`](results/rational_pivot_grid_smooth_B480_q4096_m16.json)（`N=6013574`）与 [`docs/certificate-review-2026-11-12.md` §5.1](docs/certificate-review-2026-11-12.md#51-新证书独立数值重算)；干净检出里 `--q 4096 --subdivisions 16 --verify` 输出 `verified N=6013574, upper=3006787/8388608`，见 [`docs/spool-bypass-evidence.md` §3](docs/spool-bypass-evidence.md)。
- **证书只认证一条运动，不认证最优。** [`rational_pivot_certificate.py`](rational_pivot_certificate.py) 只对指定 JSON 中某一 seed 定义的连续运动给出严格上界；不证明最优性、不证明任何渐近标度。→ [`docs/rational-pivot-certificate.md`](docs/rational-pivot-certificate.md) 开篇。
- **固定 K 枢转族的正面积障碍。** 每个等角枢转段至少扫出 `π/(8K)`，该族真实扫掠面积不随 ε→0 趋零；K 至少须随 `log(1/ε)` 增长（必要非充分）。**只限这个族。** → [`docs/findings.md`](docs/findings.md) 的「2026-09-28 证据审查：构造与证书边界」一节首条（`Δ(1+f_i²)/4 ≥ π/(8K)`）。
- **`q(B) = q∞ + c/B` 只是受测范围内的经验模型，`q∞` 不是平台值。** 拟合只覆盖 smooth 族 `B = 60/120/240/480` 核秒、3 个种子的四点曲线。该节结论 1 的标题（`1d9efcb` 起）写的是「可拟合，但受测范围内没有可外推的斜率」，同节「证据边界」又说 `q∞` 是所选 seed 的经验拟合值、不是平台值、也不是渐近定理——**以这两者为准**：`q∞` 是一个四点的拟合截距，不是任何运动的极限面积，也不是无限算力的平台。存档构造的数值范围 `[0.344088, 0.344669]` 只是与此接近，且其控制量布局（10+10）与正式 B480 源（6+6）不同、发现成本与继承关系未知，因此不能独立验证拟合值。→ [`docs/budget-quality-scaling.md`](docs/budget-quality-scaling.md) 的「证据边界」第一条；[`results/incumbent_provenance_audit_20261112.json`](results/incumbent_provenance_audit_20261112.json)（`same_motion: false`）。

**2. 已算但非定理（只能当数值候选，不得引为证书或下界）**

- ε = 0.002 的最好浮点候选 `0.310335–0.310376`（K=256 光滑枢转＋滑移，73+73 控制点，`n_sub=160`）。**它不是证书，也不是已证明的最小值**：几何是浮点采样，继承历史盆地，三次局部搜索不是独立冷启动。→ [`results/coarse_refine_0002_K256_dense.json`](results/coarse_refine_0002_K256_dense.json)，叙述见 [`docs/findings.md`](docs/findings.md) 的「加密控制形状」一节末段（第三层 K256 的 `n_sub=160` 三个区间）。
- 同一 ε 已记录的有理证书最后一档是 `q=2048` 的 `673359/2097152 ≈ 0.321083`；该序列 q→∞ 的外推不构成对 `0.310335` 的认证。→ [`docs/findings.md`](docs/findings.md)「首个有理数面积上界」一节结尾。

**3. 未得，且分三种未得**

- **更细的渐近结论（精度未得）。** Θ 阶已证（见第 1 节）；缺的是乘性常数与次阶项。`q∞` 只是四点经验外推，`f(ε)·ln(1/ε)` 在已测 ε 内仍随 ε 下降（未进入渐近区）。→ [`docs/budget-quality-scaling.md`](docs/budget-quality-scaling.md)「证据边界」。
- **`m=256 / q=16612` 那个点（未执行）。** 它没有证书，也没有任何已签物依赖它；当前授权下不可达。→ [`docs/spool-bypass-evidence.md`](docs/spool-bypass-evidence.md) §1 第 2 条。
- **跨家族外推（未外推）。** 已测四族在 B=480 的族间差距达 6.1%（smooth `.3569` vs free_pivot `.3783`），超过 3% 的未收敛信号；固定 K 的 `π/(8K)` 障碍也阻止把某族曲线搬到无限 K。不以算术把任何一族的曲线外推到另一族或无限算力。→ [`docs/budget-quality-scaling.md`](docs/budget-quality-scaling.md) 结论 2–3。

**4. 不属于本交付**

磁盘外排计数旁路（`certificate_spool.py` 与 `--spool-dir` / `--spool-budget`）从未进入任何一次提交；判词、四条自查命令与干净检出实测见 [`docs/spool-bypass-evidence.md`](docs/spool-bypass-evidence.md)。本节不重写。

**这一节之后，「已交付」指的是：** 干净检出里已实测通过的三项复验（`--verify` 证书回执、23 项单测〔5+4+14〕、独立检查；前两项数量的实测见下节）、一个 `[0.23105663, 0.35843695]` 有限宽度严格区间、一句无条件的 Θ 阶、一组明确标为数值候选的 ε = 0.002 数字，以及本节列出的三类未得。此外的一切（更细的渐近、`m=256/q=16612`、跨族外推、spool 旁路）都要重新立项、重新取证据。

## 最小复现（Python标准库，当前Windows/Python3.14.10）

**公开可复验的只有下面这五条**：它们的源、证书 JSON 与代码都在树内，
`git archive` 一个提交就能跑完。

```sh
python finite_rectangle_lower_bound.py --eps 0.005
python rational_pivot_certificate.py results/cert_source_grid_smooth_B480.json --seed 0 --q 4096 --subdivisions 16 --verify results/rational_pivot_grid_smooth_B480_q4096_m16.json
python -m unittest -v test_finite_rectangle_lower_bound.py test_direction_overlap_lower_bound.py test_rational_pivot_certificate.py
python certificate_review/centered_overlap_checks.py
python certificate_review/log_certificate_checks.py
```

（`python finite_rectangle_lower_bound.py` 与前两行必须换成本机的 `python3`；本机无 `python` 别名。）

**仅本地：`(8192,16)`、`(16384,16)`、`(4096,128)` 三个点。** 它们的证书 JSON
（`results/rational_pivot_grid_smooth_B480_q8192_m16.json`、`…_q16384_m16.json`、
`…_q4096_m128.json`）**从未进入任何一次提交**，只有本机结果目录里有，因此
公开检出里这三条 `--verify` 命令无法完成。它们的数值、上界与用法记在 `docs/finite-q-bias.md`、
`docs/matched-budget-lever.md` 两份**本机记录**里——这两份也从未进入任何一次提交，所以上面不给链接
（给了就是 404）。它们不构成发布件，也不影响 §1 的正式区间（正式上界只取 `(4096,16)` 那一条）。
（2026-12-01 更正：本页此前把这两份未提交的文档当作可点的链接，读者会撞两个 404。选择改文字而非
把两份文档提交进树，是因为 `matched-budget-lever.md` §7 连带一条 #3013 固定运动夹逼读数，
其回执同样未进树；把这一串证据面在结项时扩进发布件超出本轮授权。）
（2026-12-01 更正：本页此前把这三个点和上面那组公开命令列在同一块里，读者会白算几分钟才发现
输入不在。同一轮还把这五条命令写成了「四条」，见上方数法更正。）

`WORKSPACE.md`的Linux路径与sleep/nohup是历史环境；当前使用runtime process/reminder。初轮成果提交fe0b19a；最新阶段在上述证明/审查与本状态中定位，不覆写历史证据。

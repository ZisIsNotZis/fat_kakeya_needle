# #3013 / #3022 / #3039：B480 整轨内格（单次实跑与独立数学审阅已签）

唯一执行入口退出 **rc=0**，没有补跑。**#3039 签收固定运动下界 `L=N/q²=11930547/33554432`（`N=23,861,094`、`q=8192`）**。证据是 #3013 单次全轨计数及根独立代码／几何审阅，**没有独立全栅格重算**。执行器当时只输出 `eligible_for_review_not_run`；签收发生在执行之后，不改变 `f(1/200)` 的正式区间，也不授权新运行。

## 运行身份与决定性原始回执

- 唯一命令：`bash .scratch/3001-b480-fulltrack/run.sh --authorized-fulltrack-slot`。wrapper `run.sh` SHA-256 `363f83ee2b1885d7311804a24b3032d06b4cf47d088fbc9604f9f1f82bc5a71e`；实跑 `check.py` 原样另存 [check.executed-3013.py](check.executed-3013.py)，SHA-256 `37bee02d3fce4afb8659698c6517411098341aaac3e262f42a32569d884c21d4`。
- 冻结输入 [cert_source_grid_smooth_B480.json](../../results/cert_source_grid_smooth_B480.json)，K=32、seed=0、ε=1/200、D=10¹²、S=16；SHA 在原始回执下。33 段（32 转及 `slide-0`）、545 姿态、513 方向。两遍各 2,852,237 候选行；全局 11,733 桶。硬限仍是 4,765,877 候选行（**不是原三段的 280,475**）、114,000 全局桶、`RLIMIT_AS=512 MiB`，单核 TERM 150 s / KILL 155 s。
- 下为 `run-3013-fulltrack-once.txt` 的原始片段；省略的是段报告、部分负控和证人，不是重新写出的数字。

```text
timeout pid=327166 starttick=9413416 selected_cpu=0 MemAvailable_KiB=11052472 term_s=150 hard_s=155
worker pid=327168 starttick=9413418 cpus=[0] as_bytes=536870912
{
  "scope": "full B480 motion: 32 rotations times s=16 plus one slide, one global union; not an f bound and not a certified sweep area",
  "source_sha256": "6cc4d700f3774e0c8566534a4b79393cd74d966ec0a3bf7ee4a5ff2d4fb664d1",
  "seed": 0,
  "q": 8192,
  "samples_per_rotation": 17,
```

```text
  "candidate_total": 2852237,
```

```text
    "mirror_closure": {
      "unmirrored_N": 10,
      "mirrored_N": 18
    }
  },
  "audited_rows": 5995,
```

```text
  "global_union": {
    "N": 23861094,
    "candidate_rows": 2852237,
    "accepted_spans": 2850629,
    "row_buckets": 11733,
    "sort_comparisons": 13424710,
    "audited_union_rows": 3,
    "packed_bytes": 22958696,
    "active_buckets": 11730,
    "elapsed_ns": 3045783496,
    "scan_ns": 1511206457,
    "sort_ns": 1286378385,
    "merge_ns": 167030621,
    "union_audit_ns": 77711153
  },
  "global_miss_bound": "0.024384 (64*0.000381, slides subsumed)",
  "poses_union": 545,
  "dense_reducer_probe": {
    "pairs": 575,
    "comparisons": 2938,
    "merge_visits": 1725,
    "sort_ns": 253595,
    "merge_ns": 199396
  },
  "setup": {
    "angle_count": 513,
    "angle_ns": 4329310781,
    "motion_setup_ns": 586248,
    "compile_ns": 43645035
  },
  "budget_judgment": {
    "estimate_seconds": 56.65160450206477,
    "deadline_seconds_if_separately_authorized": 120,
    "authorized_window_seconds": 150,
    "action": "eligible_for_review_not_run",
    "rate_ns": {
      "direction": 8439202.30214425,
      "pose": 81158.31743119266,
      "row": 611.0223509643995,
      "comparison": 191.8986866791745,
      "merge_visit": 198.0852390852391
    }
  },
  "elapsed_ms": 11572.749397,
  "peak_rss_kib": 45996
}
```

从原始 JSON 离线复核：33 段候选之和恰等于全局数；33 段并集用时 2.849915180 s，在 5,995 个姿态抽验行之外还有 99 个局部及 3 个全局并集抽验行。最大分段 `Ahi−N/q²` 在 `rotate-15`（约 `0.000194463717`），各段红线均过。查证本次身份对应的 `/proc/327166/stat` 和 `/proc/327168/stat` 均 absent，CPU 槽已释放。

**静态验收差异（保留，不重跑）**：原计划文字要求先查整轨候选行和桶限再排序。实跑版本先完成 33 段局部并集（含排序），才核总候选数；全局 `raster_union` 确实在自身排序前核容量。冻结数据两项都在预算内，这一差异不改变本轮格数，但极端输入未必按草案在任何排序之前停止。按 #3022 不改执行器、不补测。

## 跑前负控与预算预测

[a/b 的共享闭包实现](check.executed-3013.py)：`raster_union` 上镜像分支把 `join_sorted(sorted(set(join_sorted(with_reflection(joined)))))` 替换为 `close_mirror(joined)`，后者只有 `join_sorted(with_reflection(joined))`。非镜像仍使用 `joined`。`closure_control()` 固定不对称原并集 10 格、正确闭包 18 格，独立显式格集相等且闭包幂等，正式负控与 dense 探针共用同一 reducer。

[c/d 审计脚本](preflight_3013.py) 没有调用 `main()`。冻结源 `rotate-31@0/16`、`@8/16`、`@16/16` 三姿态通过 `compile_pose→raster_union` 与四角审计；用有理投影独立限定 y 行、逐角求合法 i，再穷举去重格集，得到 `884290 / 1440940`（不镜像／镜像），与两支真实并集各自一致，均 `audited_union_rows=3`，另有 33 个姿态抽验行。进程内把同一 `close_mirror` 换成恒等函数（不改磁盘代码），两门预期翻红：

```text
Mirror closure negative: expected N=18 (raw N=10), got N=10
Mirror raster mismatch: expected N=1440940, got N=884290
```

| 三姿态分支 | 候选行 / 活跃桶 | 并集用时 | 每活跃桶 |
|---|---:|---:|---:|
| `mirror=False` | 24,569 / 8,191 | 25.084 ms | 3.062 µs |
| `mirror=True` | 24,569 / 8,191 | 30.932 ms | 3.776 µs |

`budget_judgment(setup, [raw], dense, mirrored['candidate_rows'])` 实际可调用，其 19.78 s 输出只为接线检查。真正跑前预测按源的区间容量（不扫描其余姿态）：2,852,237 行/遍、全局 11,733 桶、最密每桶 540 项、两遍约 29.77M 排序比较上限，结合 575 项 dense 探针及真实采样分阶段费率，`10s + 2×27.0499s = 64.10s`；因此沿用原批 150 s，无需延长。实际内层 11.573 s，不把预测当资源证明。

## 同源固定运动区间与独立签收（#3039）

- **外证（已独立重算）**：[q4096/m16 证书](../../results/rational_pivot_grid_smooth_B480_q4096_m16.json)，`rational-pivot-grid-v2-subdivided`、`N_out=6,013,574`、`q_out=4096`、`m=16`；`U=N_out/q_out²=3006787/8388608`。[外证证明](../../docs/rational-pivot-certificate.md)，[独立数值重算 §5.1](../../docs/certificate-review-2026-11-12.md#51-新证书独立数值重算)。不以未独立签收的其他 q/m 点替换正式外界。
- **内证（单次全轨计数 + 根独立代码／几何审阅）**：根核对源、实跑器、wrapper 身份；与外证同源参数、方向和 `P_i` 递推。两投影偏差 `≤412/D<512/D`；四角的整数带推出整格包含于转动的见证姿态，`slide-0` 的轴投影围栏宽 `<1` 保证整格有共同位移，连续轴移也因位移宽 `<1` 被两端并集覆盖。按 `y` 并行区间取并，镜像格索引 `i→−i−1` 后再去重。抽验及负控核查实现，不替代包含与去重论证；根未另算全栅格。
- **已签固定运动区间**：`11930547/33554432 ≤ |S_B480| ≤ 3006787/8388608`（向外显示 `[0.35555800, 0.35843695]`）。宽 `96601/33554432≈0.002878934145`，`L/U=11930547/12027148≈99.1968087530%`。这是夹逼宽度，不是实测误差或全族下界；`f(1/200)` 的正式区间、正式外证和 `+0.02%` 档判定均不改。
- `.024384` 仍为内格模板的静态漏损上限 `64·.000381`（32 转 + 32 镜像，滑移被相邻两端覆盖，不另加），不是外证误差，也不等于本次夹逼宽度。上文的预算门顺序差异照留；不续跑、不改程序或 q/m、不补测。

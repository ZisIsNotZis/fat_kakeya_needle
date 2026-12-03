"""#3046: run once, from repo root, with PYTHONPATH=. and one-CPU affinity."""
import json
import resource
import signal
import time
from pathlib import Path

# The kernel enforces the hard ceiling even inside native Clipper.
resource.setrlimit(resource.RLIMIT_CPU, (470, 475))

def stop_cpu(signum, frame):
    raise KeyboardInterrupt('470 process CPU seconds reached')

signal.signal(signal.SIGXCPU, stop_cpu)

import budget_total_integer as runner
import single_core

HERE = Path(__file__).resolve().parent


def main():
    single_core.gate()
    if any((HERE / name).exists() for name in ('cell_seed3_topk4.json',
               'cell_seed4_topk0.json', 'summary.json')):
        raise SystemExit('single-use output already exists; no retry')
    b = runner.run(runner.Family('smooth', .005), 3, 240., 159.,
                   HERE / 'cell_seed3_topk4.json', topk=4)
    b_cpu = time.process_time()
    a = runner.run(runner.Family('smooth', .005), 4, 120., 39.,
                   HERE / 'cell_seed4_topk0.json', _cpu_offset=b_cpu)
    total = time.process_time()
    a_cpu = b.get('topk_shared_cpu_s', b_cpu) + total - b_cpu
    items = b['topk']
    summary = dict(cpu_A=a_cpu, cpu_B=b_cpu, cpu_process=total,
                   seed3_shared_cpu=b.get('topk_shared_cpu_s'),
                   seed4_cpu=total-b_cpu, rank_areas=[e['numeric_outer_area'] for e in items],
                   seed4_area=a.get('numeric_outer_area'),
                   rank1_exact=b.get('topk_wiring_ok'),
                   status_seed3=b['status'], status_seed4=a['status'], decision='未判')
    if (a_cpu <= 240 and b_cpu <= 240 and b['status'] == a['status'] == 'complete'
            and summary['rank1_exact'] and len(items) == 4
            and all(e['validation']['status'] == 'ok' for e in items)):
        best_b = min(items, key=lambda e: e['numeric_outer_area'])
        best_a = min((items[0], a), key=lambda e: e['numeric_outer_area'])
        delta = best_a['numeric_outer_area'] - best_b['numeric_outer_area']
        def span(e):
            lo, hi = e['validation']['numeric_outer_area_range']
            return hi-lo
        band = max(.0000717, span(best_a) + span(best_b))
        decision = ('精复核更划算' if delta > band else '多 seed 更划算'
                    if delta < -band else '该预算档无法分辨')
        summary.update(area_A=best_a['numeric_outer_area'], area_B=best_b['numeric_outer_area'],
                       delta_A_minus_B=delta, tie_half_width=band, B_winning_rank=best_b['rank'],
                       A_winning_seed=4 if best_a is a else 3, decision=decision)
    runner.create_output(HERE / 'summary.json', summary)
    print(json.dumps(summary, ensure_ascii=False, indent=2), flush=True)


if __name__ == '__main__':
    main()

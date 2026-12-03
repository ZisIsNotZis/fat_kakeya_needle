"""Verify the #3046 archived verdict without running DE or geometry."""
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def measurement(validation):
    raw = validation['raw']
    expected = [(step, scale) for step in (.0001, .00005) for scale in (2**38, 2**40)]
    require([(r['step_fraction'], r['scale']) for r in raw] == expected,
            'four-fold instrument mismatch')
    require(validation['status'] == 'ok' and all(r['status'] == 'ok' for r in raw),
            'four-fold quality failure')
    readings = [r['numeric_outer_area'] for r in raw]
    lo, hi = min(readings), max(readings)
    require(validation['numeric_outer_area_range'] == [lo, hi] and 0 < lo <= hi
            and (hi - lo) / hi <= .005, 'invalid validation range')
    return hi, hi - lo


def verify(b, a, saved):
    for cell, seed in ((b, 3), (a, 4)):
        require(cell['family'] == 'smooth' and cell['K'] == 32
                and cell['eps'] == .005 and cell['seed'] == seed
                and cell['search_deadline_cpu_s'] == 81, 'wrong search cell')
        require(cell['status'] == 'complete' and all(cell['gates'].values()), 'cell did not pass gates')
        require(cell['environment']['affinity_core_count'] == 1 and cell['environment']['nice'] == 10,
                'single-core or niceness gate failed')
    require('topk' not in a, 'default cell contains shortlist')
    ranks = b['topk']
    require(b['topk_k'] == len(ranks) == 4 and len({tuple(e['params']) for e in ranks}) == 4,
            'wrong shortlist size or duplicate vector')
    fields = ('rank', 'call', 'coarse_area', 'params')
    details = [{key: e[key] for key in fields} for e in ranks]
    require(details == b['coarse_shortlist'] and [e['rank'] for e in ranks] == [1, 2, 3, 4]
            and ranks == sorted(ranks, key=lambda e: (e['coarse_area'], e['call'])),
            'ranked validations not tied to the coarse shortlist')
    first = ranks[0]
    require(first['params'] == b['selected_params'] and first['coarse_area'] == b['selected_search_area']
            and first['validation']['raw'] == b['validation']['raw']
            and first['numeric_outer_area'] == b['numeric_outer_area']
            and b['topk_wiring_ok'] is True, 'rank-1 identity contradicted')
    for entry in [a, b, *ranks]:
        require(measurement(entry['validation'])[0] == entry['numeric_outer_area'], 'area is not max of four')
    winner_a = min((a, b), key=lambda e: e['numeric_outer_area'])
    winner_b = min(ranks, key=lambda e: e['numeric_outer_area'])
    area_a, span_a = measurement(winner_a['validation'])
    area_b, span_b = measurement(winner_b['validation'])
    delta = area_a - area_b
    band = max(.0000717, span_a + span_b)
    decision = ('精复核更划算' if delta > band else '多 seed 更划算' if delta < -band
                else '该预算档无法分辨')
    expected = dict(area_A=area_a, area_B=area_b, delta_A_minus_B=delta,
                    tie_half_width=band, decision=decision,
                    B_winning_rank=winner_b['rank'], A_winning_seed=winner_a['seed'])
    require(all(saved[k] == v for k, v in expected.items()), 'summary does not match raw areas')
    shared = b['topk_shared_cpu_s']
    cpu_b = a['cpu_offset_s']
    cpu_a = shared + saved['cpu_process'] - cpu_b
    require((saved['cpu_A'], saved['cpu_B'], saved['seed3_shared_cpu']) == (cpu_a, cpu_b, shared)
            and 0 < cpu_a <= 240 and 0 < cpu_b <= 240
            and 0 < saved['cpu_process'] <= 475, 'CPU accounting or cap mismatch')
    return expected


def main():
    b, a, saved = [json.loads((HERE / name).read_text(encoding='utf-8')) for name in
                   ('cell_seed3_topk4.json', 'cell_seed4_topk0.json', 'summary.json')]
    for cell in (b, a):
        for source in cell['code_sha256']:
            digest = hashlib.sha256((ROOT / source['file']).read_bytes()).hexdigest()
            require(digest == source['sha256'], f"source differs: {source['file']}")
    print(json.dumps(verify(b, a, saved), ensure_ascii=False))


if __name__ == '__main__':
    main()

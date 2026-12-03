"""#3013 preflight: three frozen poses rasterized, no call to check.main().

The rest of the frozen source is only compiled for interval occupancy and setup
rates. No other pose is scanned, sorted into raster buckets, or counted for area.
"""
from collections import Counter
from fractions import Fraction as F
import json
from pathlib import Path
import runpy
from time import perf_counter_ns as now


HERE = Path(__file__).resolve().parent
M = runpy.run_path(str(HERE / 'check.py'), run_name='preflight_3013')
need = M['need']


def exhaustive_counts(poses):
    """Independent Fraction corner oracle, then enumerate unique (i, j) cells."""
    q = M['Q']
    y_ranges = []
    for pose in poses:
        (_, py), (ux, uy) = pose.reference()
        axial, transverse = pose.bands()
        # Invert the projection map: y - py = (uy*a + ux*b)/(ux²+uy²).
        # Don't use Raster.candidate_y or cert.rect to choose the oracle rows.
        norm2 = ux*ux+uy*uy
        y_extrema = [py+(uy*a+ux*b)/norm2 for a in axial for b in transverse]
        floor, ceil = M['cert'].floor, M['cert'].ceil
        y_ranges.append((floor(q*min(y_extrema))-1, ceil(q*max(y_extrema))+1))
    raw = closed = 0
    for j in range(min(lo for lo, _ in y_ranges), max(hi for _, hi in y_ranges)+1):
        xs = set()
        for pose, (lo, hi) in zip(poses, y_ranges, strict=True):
            if lo <= j <= hi and (span := M['corner_oracle_row'](pose, j)) is not None:
                xs.update(range(span[0], span[1]+1))
        raw += len(xs)
        closed += len(xs | {-i-1 for i in xs})
    return raw, closed


def bucket_capacity(rasters):
    # Event sweep: these are *candidate* multiplicities, not measured acceptance.
    delta = Counter()
    for r in rasters:
        low, high = r.candidate_y
        delta[low] += 1
        delta[high+1] -= 1
    positions = sorted(delta)
    counts = Counter()
    n = 0
    for left, right in zip(positions, positions[1:]):
        n += delta[left]
        counts[n] += right-left
    return counts


def count_work(hist):
    def comparisons(n):
        if n < 2:
            return 0
        k = (n-1).bit_length()
        return n*k - (1 << k) + 1  # worst-case balanced mergesort comparison count
    return {'candidate_rows': sum(n*k for n, k in hist.items()),
            'allocated_buckets': sum(hist.values()),
            'active_bucket_cap': sum(k for n, k in hist.items() if n),
            'max_pairs_per_bucket': max(hist),
            'sort_comparison_cap': sum(comparisons(n)*k for n, k in hist.items())}


def forecast(compiled, setup, raw, mirrored, dense, audit_ns):
    local_hist = Counter()
    for group in compiled:
        local_hist.update(bucket_capacity(group))
    global_hist = bucket_capacity([r for group in compiled for r in group])
    local, whole = map(count_work, (local_hist, global_hist))
    need(local['candidate_rows'] == whole['candidate_rows'] <= M['FULL_ROWS'] and
         whole['allocated_buckets'] <= M['MAX_Y_BUCKETS'], 'Preflight capacity failed')
    scan = max(F(m['scan_ns'], m['candidate_rows']) for m in (raw, mirrored))
    # Dense 575-pair probe covers high multiplicity; sparse three-pose rates
    # also include packed reads and fixed sort-call overhead per comparison.
    sort = max(F(raw['sort_ns'], raw['sort_comparisons']),
               F(mirrored['sort_ns'], mirrored['sort_comparisons']),
               F(dense['sort_ns'], dense['comparisons']))
    merge = max(F(raw['merge_ns'], raw['accepted_spans']),
                F(mirrored['merge_ns'], mirrored['accepted_spans']),
                F(dense['merge_ns'], dense['merge_visits']))
    overhead = max(F(m['elapsed_ns']-sum(m[k] for k in
                        ('scan_ns', 'sort_ns', 'merge_ns', 'union_audit_ns')), m['row_buckets'])
                   for m in (raw, mirrored))
    # The union checks at most 3 rows per pass, each touching no more than all
    # the rasters in the pass. Deliberately charge fixed probe cost per pose.
    probe = max(F(m['union_audit_ns'], 3*m['audited_union_rows']) for m in (raw, mirrored))
    poses = M['POSES']
    phases = {'setup': sum(setup[k] for k in ('angle_ns', 'motion_setup_ns', 'compile_ns')),
              'row_scan': 2*whole['candidate_rows']*scan,
              'sort': (local['sort_comparison_cap']+whole['sort_comparison_cap'])*sort,
              'merge_and_count': (2*local['candidate_rows']+4*whole['candidate_rows'])*merge,
              'bucket_overhead': (local['allocated_buckets']+whole['allocated_buckets'])*overhead,
              'audits': poses*(F(audit_ns, 3)+6*probe)}
    for work in (local, whole):
        # Allow even singly populated buckets a sort/extract cost, and cover
        # fixed cost on wide dense buckets in addition to comparison cost.
        phases['sort'] += work['active_bucket_cap'] * max(F(m['sort_ns'], m['active_buckets'])
                                                         for m in (raw, mirrored))
    seconds = 10+2*sum(phases.values())/10**9
    return {'local_capacity': local, 'global_capacity': whole,
            'rates_ns': {k: float(v) for k, v in dict(scan_per_candidate=scan, sort_per_comparison=sort,
                       merge_per_visit=merge, overhead_per_allocated_bucket=overhead,
                       audit_per_pose=F(audit_ns, 3), probe_per_pose_row=probe).items()},
            'raw_phase_seconds': {k: float(v/10**9) for k, v in phases.items()},
            'guarded_seconds': float(seconds), 'method': '10s + 2x modeled raw, not a time guarantee'}


def main():
    sha, record = M['cert'].source_record(M['SOURCE'], 0)
    need(sha == M['SOURCE_SHA'], 'Frozen source mismatch')
    lo, hi = M['cert'].pi_interval()
    groups, setup = M['source_groups'](record, lo, hi)
    started = now()
    compiled = [[M['compile_pose'](p) for p in group] for group in groups]
    setup['compile_ns'] = now()-started
    sample = [compiled[31][j] for j in (0, 8, 16)]
    poses = [r.pose for r in sample]
    started = now()
    audits = [M['audit_raster'](r) for r in sample]
    audit_ns = now()-started

    started = now()
    raw_want, mirrored_want = exhaustive_counts(poses)
    oracle_ns = now()-started
    limit = 3*8235
    raw = M['raster_union'](sample, limit, mirror=False)
    mirrored = M['raster_union'](sample, limit, mirror=True)

    def verify_mirror(result):
        need(result['N'] == mirrored_want and result['audited_union_rows'] > 0,
             f'Mirror raster mismatch: expected N={mirrored_want}, got N={result["N"]}')

    need(raw['N'] == raw_want and raw['audited_union_rows'] > 0, 'Unmirrored raster mismatch')
    verify_mirror(mirrored)
    closure = M['closure_control']()
    # Mutate only the mirror reducer in memory, leaving mirror=True and the rest
    # of packed raster construction unchanged. The positive gate must go red.
    env = M['raster_union'].__globals__
    original_close = env['close_mirror']
    red = {}
    try:
        env['close_mirror'] = lambda joined: joined
        for name, run, expected in (
                ('integer_control', M['closure_control'], 'Mirror closure negative:'),
                ('raster_oracle', lambda: verify_mirror(M['raster_union'](sample, limit, mirror=True)),
                 'Mirror raster mismatch:')):
            try:
                run()
            except SystemExit as exc:
                need(str(exc).startswith(expected), f'Mutation hit wrong gate: {exc}')
                red[name] = str(exc)
            else:
                raise SystemExit(f'Mirror omission survived {name}')
    finally:
        env['close_mirror'] = original_close

    dense = M['dense_reducer_probe']()
    budget = M['budget_judgment'](setup, [raw], dense, mirrored['candidate_rows'])
    estimate = forecast(compiled, setup, raw, mirrored, dense, audit_ns)
    for m in (raw, mirrored):
        m['ns_per_active_bucket'] = m['elapsed_ns']/m['active_buckets']
    print(json.dumps({'source_sha256': sha, 'poses': [p.label for p in poses],
                      'exhaustive_N': [raw_want, mirrored_want], 'oracle_ns': oracle_ns,
                      'independent_pose_audit_rows': sum(n for _, n in audits), 'independent_pose_audit_ns': audit_ns,
                      'unmirrored': raw, 'mirrored': mirrored, 'closure': closure, 'mirror_omission_red': red,
                      'dense': dense, 'setup': setup, 'budget_signature_smoke': budget,
                      'fulltrack_forecast': estimate}, indent=2))


if __name__ == '__main__':
    main()

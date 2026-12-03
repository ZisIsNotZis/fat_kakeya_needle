"""Frozen B480 inner raster feasibility run; not an independently reviewed certificate."""
from __future__ import annotations

from array import array
from dataclasses import dataclass
from fractions import Fraction as F
import json
import os
from pathlib import Path
import resource
import sys
from time import perf_counter_ns as now

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
import rational_pivot_certificate as cert

Q, K, S, D = 8192, 32, 16, cert.D
EPS, W, E = F(1, 200), F(1, 400), F(512, D)
SCALE = Q * D * D
SOURCE = ROOT / 'results/cert_source_grid_smooth_B480.json'
SOURCE_SHA = '6cc4d700f3774e0c8566534a4b79393cd74d966ec0a3bf7ee4a5ff2d4fb664d1'
LOCAL = tuple((f'rotate-{i}', 17 * 8235) for i in range(K)) + (('slide-0', 485),)
# PILOT_ROWS is 2988's three-segment cap, kept here only as a historical anchor so a
# future reader can see it is NOT this entry's budget. This file asserts FULL_ROWS.
PILOT_ROWS, MAX_Y_BUCKETS, FULL_ROWS = 280_475, 114_000, 4_765_877
AS_BYTES = 512 * 2**20
POSES = K*(S+1)+1
CORNERS = ((0, 0), (1, 0), (0, 1), (1, 1))
Pair = tuple[int, int]
Box = tuple[Pair, Pair]


def need(ok, why):
    if not ok:
        raise SystemExit(why)


def cdiv(n, d):
    # d is positive.
    return -((-n) // d)


@dataclass(frozen=True)
class Pose:
    label: str
    pivot: Box
    axis: Box
    f: F
    beta: F = F(0)  # For a slide, all shifts at this fixed angle are available.

    def bands(self):
        a, b = (1 + self.f) / 2, (1 - self.f) / 2
        return (-a + min(0, self.beta), b + max(0, self.beta)), (-W, W)

    def reference(self):
        return tuple(F(v[0], D) for v in self.pivot), tuple(F(v[0], D) for v in self.axis)


@dataclass(frozen=True)
class Raster:
    pose: Pose
    candidate_y: Pair
    box_x: Pair
    box_y: Pair
    # Each band requires lo <= ax*i + ay*j <= hi, with ax >= 0.
    strips: tuple[tuple[int, int, int, int], ...]

    def row(self, j: int) -> Pair | None:
        if not self.box_y[0] <= j <= self.box_y[1]:
            return None
        lo, hi = self.box_x
        for ax, ay, low, high in self.strips:
            l, h = low - ay*j, high - ay*j
            if ax == 0:
                if not l <= 0 <= h:
                    return None
            else:
                lo, hi = max(lo, cdiv(l, ax)), min(hi, h // ax)
            if lo > hi:
                return None
        return lo, hi


def check_shape(groups, angle_count):
    # The single owner of the full-track shape. Called inside source_groups (so the
    # formal entry cannot proceed on a wrong layout) and by precheck.py (so a green
    # precheck is the same assertion the entry makes, not a parallel copy).
    lengths = tuple(map(len, groups))
    need(angle_count == (K+1) + K*(S-1), 'Direction count is not coarse knots + K*(S-1)')
    need(angle_count == 513, 'Full-track direction count must be 513')
    need(len(groups) == K+1, 'Expected 32 rotation groups plus one slide group')
    need(lengths == (S+1,)*K + (1,), 'Pose layout is not (17,)*32 + (1,)')
    need(sum(lengths) == POSES, 'Pose total is not 545')
    return {'angle_count': angle_count, 'group_lengths': lengths, 'poses': sum(lengths)}


def source_groups(record, pl, ph):
    need(record['K'] == K and record['eps'] == EPS and (record['Nf'], record['Nb']) == (6, 6),
         'Unexpected B480 source layout')
    y0, f, beta = cert.full_parameters(record)
    need(max(map(abs, f)) == abs(f[31]) < F(885, 1000) and min(map(abs, f)) == abs(f[24]),
         'Rotation shape identity mismatch')
    need(max(map(abs, beta)) == beta[0] < F(96, 1000) and beta[0] > 0,
         'Slide shape identity mismatch')
    # Coarse directions give the initial x closure; every rotation also gets
    # its interior directions. No polygons or outer-cell scan.
    fine = K*S
    indices = sorted({j*S for j in range(K+1)} |
                     {i*S+j for i in range(K) for j in range(1, S)})
    # 33 coarse knots (j*S, j=0..K) plus K*(S-1)=480 interior directions:
    # every one of the 32 rotations gets S-1 interior angles. 33+480=513.
    need(len(indices) == (K+1) + K*(S-1), 'Unexpected direction request')
    need(len(indices) == 513, 'Full-track direction count must be 513')

    def at(j):
        if j == 0:
            return (D, D), (0, 0)
        if j == fine:
            return (0, 0), (D, D)
        xl, xh = pl*j/(2*fine), ph*j/(2*fine)
        sl, sh = cert.series_interval(xl, True)[0], cert.series_interval(xh, True)[1]
        cl, ch = cert.series_interval(xh, False)[0], cert.series_interval(xl, False)[1]
        axis = cert.outward(cl, ch), cert.outward(sl, sh)
        need(all(0 <= lo <= hi <= D and hi-lo <= 2 for lo, hi in axis), 'Direction enclosure too wide')
        return axis

    t = now()
    axes = {j: at(j) for j in indices}
    angle_ns = now()-t
    t = now()
    gamma = [v + (f[i+1]-f[i])/2 for i, v in enumerate(beta)]
    need(sum(map(abs, gamma)) < F(58, 10), 'Pivot excursion exceeds prebudget')
    steps = [tuple(cert.mul(axis, g) for axis in axes[(i+1)*S]) for i, g in enumerate(gamma)]
    # Algebraically x(P_i) is minus the remaining horizontal drift, y(P_i) is
    # the accrued vertical drift plus y0. At P31 the remaining sum is empty.
    xs = [(0, 0)] * K
    ys = [cert.outward(y0, y0)]
    for i in range(K-2, -1, -1):
        xs[i] = cert.add(xs[i+1], cert.neg(steps[i][0]))
    for _, dy in steps:
        ys.append(cert.add(ys[-1], dy))
    pivots = tuple(zip(xs, ys, strict=True))
    need(all(0 <= hi-lo <= 202 for p in pivots for lo, hi in p), 'Pivot enclosure too wide')
    groups = [[Pose(f'rotate-{i}@{j}/{S}', pivots[i], axes[i*S+j], f[i])
               for j in range(S+1)] for i in range(K)]
    groups.append([Pose('slide-0', pivots[0], axes[S], f[0], beta[0])])
    check_shape(groups, len(indices))
    return groups, {'angle_count': len(indices), 'angle_ns': angle_ns, 'motion_setup_ns': now()-t}


def closed_box_cells(p):
    return cert.ceil(Q*(F(p, D)-2)), cert.floor(Q*(F(p, D)+2))-1


def compile_pose(pose):
    px, py = (v[0] for v in pose.pivot)
    ux, uy = (v[0] for v in pose.axis)
    x_box, y_box = closed_box_cells(px), closed_box_cells(py)
    strips = []
    for (cx, cy), (lo, hi) in zip(((ux, uy), (-uy, ux)), pose.bands(), strict=True):
        ax, ay = D*cx, D*cy
        bias = -Q*(px*cx + py*cy)
        low = cert.ceil((lo+E)*SCALE) - bias - min(0, ax) - min(0, ay)
        high = cert.floor((hi-E)*SCALE) - bias - max(0, ax) - max(0, ay)
        strips.append((ax, ay, low, high) if ax >= 0 else (-ax, -ay, -high, -low))
    y_boxes = [y for _, y in cert.rect(pose.pivot, pose.axis, pose.f, EPS)]
    if pose.beta:
        shift = cert.mul(pose.axis[1], pose.beta)
        y_boxes.extend([cert.add(v, shift) for v in y_boxes])
    y_lo = cdiv(Q*min(lo for lo, _ in y_boxes), D)-1
    y_hi = Q*max(hi for _, hi in y_boxes)//D
    return Raster(pose, (max(y_lo, y_box[0]), min(y_hi, y_box[1])), x_box, y_box, tuple(strips))


def corner_points(cell):
    i, j = cell
    return [(F(i+x, Q), F(j+y, Q)) for x, y in CORNERS]


def nominal_point(pose, point):
    (px, py), (ux, uy) = pose.reference()
    x, y = point[0]-px, point[1]-py
    return x*ux+y*uy, y*ux-x*uy


def nominal_pass(pose, point):
    return all(lo+E <= dot <= hi-E for dot, (lo, hi) in
               zip(nominal_point(pose, point), pose.bands(), strict=True))


def corner_oracle_row(pose, j):
    # Independent row arithmetic: constrain every corner separately over Q.
    # Does not use the optimized strip constants, pruning or sign-normalization.
    (px, py), (ux, uy) = pose.reference()
    lo, hi = cert.ceil(Q*(px-2)), cert.floor(Q*(px+2))-1
    for x, y in CORNERS:
        yy = F(j+y, Q)-py
        if not -2 <= yy <= 2:
            return None
        for (u, v), (low, high) in zip(((ux, uy), (-uy, ux)), pose.bands(), strict=True):
            linear = u/Q
            bias = u*(F(x, Q)-px)+v*yy
            l, h = low+E-bias, high-E-bias
            if linear == 0:
                if not l <= 0 <= h:
                    return None
            else:
                a, b = sorted((l/linear, h/linear))
                lo, hi = max(lo, cert.ceil(a)), min(hi, cert.floor(b))
            if lo > hi:
                return None
    return lo, hi


def iproduct(a, b):
    p = [x*y for x in a for y in b]
    return min(p), max(p)


def interval_support(pose, cell):
    u = tuple(tuple(F(v, D) for v in pair) for pair in pose.axis)
    frames = (u, ((-u[1][1], -u[1][0]), u[0]))
    result = [[], []]
    for point in corner_points(cell):
        deltas = [(x-F(hi, D), x-F(lo, D)) for x, (lo, hi) in zip(point, pose.pivot, strict=True)]
        for hits, (ux, uy) in zip(result, frames, strict=True):
            l, h = iproduct(deltas[0], ux)
            a, b = iproduct(deltas[1], uy)
            hits.append((l+a, h+b))
    return tuple((min(lo for lo, _ in hits), max(hi for _, hi in hits)) for hits in result)


def common_shift(lo, hi, f, beta):
    a, b = (1+f)/2, (1-f)/2
    if hi-lo > 1:
        return None
    d = max(min(0, beta), hi-b)
    return d if d <= min(max(0, beta), lo+a) else None


def audit_witness(pose, cell):
    dots = [nominal_point(pose, p) for p in corner_points(cell)]
    projection = min(v[0] for v in dots)-E, max(v[0] for v in dots)+E
    d = common_shift(*projection, pose.f, pose.beta)
    need(d is not None, f'No shared pose at {pose.label}, {cell}')
    (l, h), (nlo, nhi) = interval_support(pose, cell)
    a, b = (1+pose.f)/2, (1-pose.f)/2
    need(-a <= l-d <= h-d <= b and -W <= nlo <= nhi <= W,
         f'Independent four-corner witness failed at {pose.label}, {cell}')
    t = d/pose.beta if pose.beta else F(0)
    return {'pose': pose.label, 'cell': cell, 't': str(t), 'pivot_ticks': pose.pivot,
            'axis_ticks': pose.axis, 'support_axial_at_t': [str(l-d), str(h-d)],
            'support_transverse': [str(nlo), str(nhi)]}


def audit_raster(raster):
    pose = raster.pose
    # Compare the pruning y box against an independent interval evaluation of
    # the swept rectangle's four y extrema, without using cert.rect/mul.
    (_, py), (ux, uy) = pose.pivot, pose.axis
    axial, transverse = pose.bands()
    yr_a, yr_b = iproduct(axial, tuple(F(v, D) for v in uy)), iproduct(transverse, tuple(F(v, D) for v in ux))
    outer_lo = F(py[0], D)+yr_a[0]+yr_b[0]
    outer_hi = F(py[1], D)+yr_a[1]+yr_b[1]
    low, high = raster.candidate_y
    need(low <= cert.ceil(Q*outer_lo)-1 <= cert.floor(Q*outer_hi) <= high,
         f'Candidate y pruning failed at {pose.label}')
    rows = sorted({low-1, high+1, low, high} | {low + i*(high-low)//8 for i in range(1, 8)})
    witness = None
    for j in rows:
        span = raster.row(j)
        need(span == corner_oracle_row(pose, j), f'Row arithmetic mismatch at {pose.label}, y={j}')
        if not low <= j <= high:
            need(span is None, f'Passing span escaped enumeration at {pose.label}, y={j}')
        if span is not None:
            l, h = span
            for i in {l, h}:
                result = audit_witness(pose, (i, j))
                if witness is None:
                    witness = result
    need(witness is not None, f'No audited positive at {pose.label}')
    return witness, len(rows)


def reflect(span):
    lo, hi = span
    return -hi-1, -lo-1


def sorted_pairs(pairs):
    if len(pairs) <= 1:
        return pairs, 0
    mid = len(pairs)//2
    left, a = sorted_pairs(pairs[:mid])
    right, b = sorted_pairs(pairs[mid:])
    out, i, j, n = [], 0, 0, a+b
    while i < len(left) and j < len(right):
        n += 1
        if left[i] <= right[j]:
            out.append(left[i]); i += 1
        else:
            out.append(right[j]); j += 1
    out.extend(left[i:])
    out.extend(right[j:])
    return out, n


def join_sorted(spans):
    out = []
    for lo, hi in spans:
        if out and lo <= out[-1][1]+1:
            out[-1] = (out[-1][0], max(out[-1][1], hi))
        else:
            out.append((lo, hi))
    return out


def with_reflection(disjoint):
    # Both runs are already sorted. Consume mirrors in reverse original order.
    i, j = 0, len(disjoint)-1
    while i < len(disjoint) and j >= 0:
        mirrored = reflect(disjoint[j])
        if disjoint[i] <= mirrored:
            yield disjoint[i]; i += 1
        else:
            yield mirrored; j -= 1
    yield from disjoint[i:]
    for k in range(j, -1, -1):
        yield reflect(disjoint[k])


def negative_controls(compiled):
    axis = compiled[31][-1]
    need(axis.pose.axis == ((0, 0), (D, D)) and axis.pose.pivot[0] == (0, 0),
         'Expected exact vertical source endpoint')
    j = Q*axis.pose.pivot[1][0]//D
    bad = corner_points((20, j))
    need(nominal_pass(axis.pose, bad[0]) and bad[0][0] < W < bad[1][0] and
         axis.row(j) == (-20, 19) and reflect((-20, -20)) == (19, 19) and -(-20) == 20,
         'Vertical off-by-one/mirror negative did not discriminate')
    oblique = Pose('exact-oblique-negative', ((0, 0), (0, 0)), ((3*D//5,)*2, (4*D//5,)*2), F(0))
    oblique_raster = compile_pose(oblique)
    bad = corner_points((0, 34))
    center = F(1, 2*Q), F(69, 2*Q)
    good, rejected = oblique_raster.row(33), oblique_raster.row(34)
    need(nominal_pass(oblique, center) and nominal_point(oblique, bad[2])[1] > W and
         good is not None and good[0] <= 0 <= good[1] and
         (rejected is None or not rejected[0] <= 0 <= rejected[1]), 'Oblique center negative failed')
    slide = compiled[K][0]
    (xl, xh), _ = slide.pose.bands()
    need(xh-xl == 1+slide.pose.beta > 1 and common_shift(xl, xh, slide.pose.f, slide.pose.beta) is None,
         'Slide endpoint stitching negative failed')
    # Construct a cell well inside the swept extension, requiring an interior
    # time for our common-shift chooser, not relying on a boundary fluke.
    p, u = slide.pose.reference()
    b = (1-slide.pose.f)/2
    cell = tuple(cert.floor(Q*(pv+(b+slide.pose.beta/2)*uv)) for pv, uv in zip(p, u, strict=True))
    s = slide.row(cell[1])
    need(s is not None and s[0] <= cell[0] <= s[1], 'Slide interior cell not admitted')
    witness = audit_witness(slide.pose, cell)
    need(0 < F(witness['t']) < 1, 'Slide interior witness is not an interior time')
    return {'vertical_rejected_cell': [20, j], 'vertical_span': [-20, 19],
            'oblique_center_only_cell': [0, 34], 'oblique_good_cell': [0, 33],
            'slide_wide_interval_rejected': [str(xl), str(xh)], 'slide_interior_witness': witness}


def close_mirror(joined):
    # Merge the already ordered union and its reflection. Since reflect is an
    # involution, the resulting union is already closed; there is no second pass.
    return join_sorted(with_reflection(joined))


def closure_control():
    # Asymmetric input on purpose: the original union has 10 cells; adding its
    # reflection and deduplicating the 2 shared cells gives 18, not 10 or 20.
    joined = [(-9, -7), (-2, 0), (3, 5), (11, 11)]
    raw = {i for lo, hi in joined for i in range(lo, hi+1)}
    closed = close_mirror(joined)
    closed_n = sum(hi-lo+1 for lo, hi in closed)
    need(closed_n == 18 and len(raw) == 10 and
         {i for lo, hi in closed for i in range(lo, hi+1)} == raw | {-i-1 for i in raw},
         f'Mirror closure negative: expected N=18 (raw N=10), got N={closed_n}')
    need(close_mirror(closed) == closed, 'Mirror closure is not idempotent')
    return {'unmirrored_N': len(raw), 'mirrored_N': closed_n}


def dense_reducer_probe():
    # A bounded, non-geometric row approaching the prospective full bucket size.
    pairs = [(3*i, 3*i+1) for i in range(-287, 288)]
    pairs = pairs[::2][::-1] + pairs[1::2]
    t = now()
    ordered, comparisons = sorted_pairs(pairs)
    sort_ns = now()-t
    t = now()
    joined = join_sorted(ordered)
    union = close_mirror(joined)
    merge_ns = now()-t
    cells = {i for lo, hi in pairs for i in range(lo, hi+1)}
    need(ordered == sorted(pairs) and comparisons <= 10*len(pairs) and
         {i for lo, hi in union for i in range(lo, hi+1)} == cells | {-i-1 for i in cells},
         'Dense sort/mirror/dedup oracle failed')
    return {'pairs': len(pairs), 'comparisons': comparisons, 'merge_visits': len(pairs)+2*len(joined),
            'sort_ns': sort_ns, 'merge_ns': merge_ns}


def raster_union(rasters, limit, mirror=False):
    started = now()
    need(array('i').itemsize == array('I').itemsize == 4, 'Expected packed 32-bit arrays')
    ymin = min(r.candidate_y[0] for r in rasters)
    ymax = max(r.candidate_y[1] for r in rasters)
    height = ymax-ymin+1
    need(0 < height <= MAX_Y_BUCKETS, 'Candidate y bucket cap exceeded')
    caps = array('I', [0])*height
    total = 0
    for r in rasters:
        low, high = r.candidate_y
        n = high-low+1
        need(0 < n <= (485 if r.pose.beta else 8235), 'Single-pose candidate cap exceeded')
        total += n
        need(total <= limit, 'Local candidate cap exceeded')
        for k in range(low-ymin, high-ymin+1):
            caps[k] += 1
    offsets = array('I', [0])*(height+1)
    for k, cap in enumerate(caps):
        offsets[k+1] = offsets[k]+cap
    need(offsets[-1] == total and max(caps) <= len(rasters), 'Candidate prefix mismatch')
    cursors = offsets[:-1]
    lhs, rhs = array('i', [0])*total, array('i', [0])*total
    accepted = 0
    for r in rasters:
        low, high = r.candidate_y
        for j in range(low, high+1):
            x = r.row(j)
            if x is not None:
                k = j-ymin
                slot = cursors[k]
                need(slot < offsets[k+1], 'Packed row capacity exceeded')
                lhs[slot], rhs[slot] = x
                cursors[k] += 1
                accepted += 1
    scan_ns = now()-started
    n = comparisons = sort_ns = merge_ns = audited_union_rows = active_buckets = union_audit_ns = 0
    row_probes = {height*k//8 for k in (2, 4, 6)}
    for bucket, (start, stop) in enumerate(zip(offsets, cursors)):
        if stop <= start:
            continue
        active_buckets += 1
        t = now()
        pairs, count = sorted_pairs([(lhs[i], rhs[i]) for i in range(start, stop)])
        sort_ns += now()-t
        comparisons += count
        t = now()
        joined = join_sorted(pairs)
        # The .024384 bound counts both halves. Mirror within each row using
        # i -> -i-1; the unmirrored path keeps the original per-segment union.
        spans = close_mirror(joined) if mirror else joined
        n += sum(hi-lo+1 for lo, hi in spans)
        merge_ns += now()-t
        if bucket in row_probes:
            t = now()
            j = bucket+ymin
            want = [span for r in rasters if r.candidate_y[0] <= j <= r.candidate_y[1]
                    if (span := corner_oracle_row(r.pose, j)) is not None]
            left, right = joined[len(joined)//2]
            center = (left+right)//2
            def tiny_set(spans):
                return {x for lo, hi in spans for x in range(max(lo, center-32), min(hi, center+32)+1)}
            need(pairs == sorted(want) and tiny_set(want) == tiny_set(joined), f'Packed union mismatch at y={j}')
            audited_union_rows += 1
            union_audit_ns += now()-t
    need(0 < comparisons <= 10*total or (len(rasters) == 1 and comparisons == 0), 'Sort comparison cap failed')
    need(0 < n and 0 < accepted <= total and audited_union_rows > 0,
         'No certified cells or audited unions, or too many accepted spans')
    return {'N': n, 'candidate_rows': total, 'accepted_spans': accepted, 'row_buckets': height,
            'sort_comparisons': comparisons, 'audited_union_rows': audited_union_rows, 'packed_bytes': 4*(len(caps)+len(offsets)+len(cursors)+len(lhs)+len(rhs)),
            'active_buckets': active_buckets, 'elapsed_ns': now()-started,
            'scan_ns': scan_ns, 'sort_ns': sort_ns, 'merge_ns': merge_ns, 'union_audit_ns': union_audit_ns}


def local_bounds(metrics, pose, pl, ph):
    lo, _ = pose.bands()[0]
    if pose.beta:
        alo = ahi = EPS*(1+abs(pose.beta))
        limit = F(415, 10**6)
    else:
        a = -lo
        radius_term = (a*a+(1-a)**2)/2
        alo = EPS+(pl/64)*(radius_term-4*W*W)
        ahi = EPS+(ph/64)*(radius_term+W*W)
        limit = F(381, 10**6)
        need(0 < ahi-alo < F(154, 10**8), 'Polar enclosure width mismatch')
    area = F(metrics['N'], Q*Q)
    need(0 < area <= ahi and ahi-area < limit, f'Local-area acceptance failed at {pose.label}: N={metrics["N"]}')
    return {'area_lower': str(area), 'continuous_lo': str(alo), 'continuous_hi': str(ahi),
            'coverage_lo': str(area/ahi), 'coverage_hi': str(min(F(1), area/alo)),
            'coverage_lo_decimal': float(area/ahi), 'coverage_hi_decimal': float(min(F(1), area/alo)),
            'miss_lo': str(max(0, alo-area)), 'miss_hi': str(ahi-area)}


def budget_judgment(setup, metrics, dense, extra_rows=0):
    # Rates are an engineering veto, not a resource proof or scope to re-run.
    angle_rate = F(setup['angle_ns'], setup['angle_count'])
    pose_rate = F(setup['compile_ns']+setup['motion_setup_ns'], POSES)
    scan_rate = max(F(row['scan_ns'], row['candidate_rows']) for row in metrics)
    sort_rate = max(F(row['sort_ns'], row['sort_comparisons']) for row in metrics if row['sort_comparisons'])
    sort_rate = max(sort_rate, F(dense['sort_ns'], dense['comparisons']))
    merge_rate = max(max(F(row['merge_ns'], row['accepted_spans']) for row in metrics),
                     F(dense['merge_ns'], dense['merge_visits']))
    # Two passes over the rows are actually executed: the 33 per-segment red-line
    # unions, then one global union. Charging them separately keeps the veto honest
    # instead of pricing the global pass at zero.
    rows = sum(int(row['candidate_rows']) for row in metrics) + int(extra_rows)
    need(int(extra_rows) <= FULL_ROWS, 'Global-pass candidate rows exceed FULL_ROWS before pricing')
    raw_ns = 513*angle_rate + 545*pose_rate + rows*(scan_rate+10*sort_rate+4*merge_rate)
    seconds = 10+2*raw_ns/10**9
    return {'estimate_seconds': float(seconds), 'deadline_seconds_if_separately_authorized': 120,
            'authorized_window_seconds': 150,
            'action': 'eligible_for_review_not_run' if seconds < 120 else 'stop_current_implementation_budget',
            'rate_ns': {key: float(rate) for key, rate in
                        zip(('direction', 'pose', 'row', 'comparison', 'merge_visit'),
                            (angle_rate, pose_rate, scan_rate, sort_rate, merge_rate), strict=True)}}


def main():
    t0 = now()
    need(sys.argv[1:] == ['--frozen-fulltrack-slot'], 'Use the authorized wrapper only')
    cpus = sorted(os.sched_getaffinity(0))
    need(len(cpus) == 1 and resource.getrlimit(resource.RLIMIT_AS) == (AS_BYTES,)*2,
         'Required single CPU and 512 MiB limit not set')
    ticks = Path('/proc/self/stat').read_text().rsplit(')', 1)[1].split()[19]
    print(f'worker pid={os.getpid()} starttick={ticks} cpus={cpus} as_bytes={AS_BYTES}', file=sys.stderr, flush=True)
    sha, record = cert.source_record(SOURCE, 0)
    need(sha == SOURCE_SHA and D == 10**12 and D % Q != 0, 'Frozen source or denominator mismatch')
    pl, ph = cert.pi_interval()
    t = F(3, 2*Q)+2*E
    need(2*(W-t) > ph/(2*K*S) and 2/F(Q)+2*E < 1 and t < F(184, 10**6) and
         2*t*(1+EPS)+(ph/64)*(t+5*W*W) < F(381, 10**6), 'Static coverage inequality failed')
    groups, setup = source_groups(record, pl, ph)
    now_compile = now()
    compiled = [[compile_pose(p) for p in group] for group in groups]
    setup['compile_ns'] = now()-now_compile
    # Same validator the precheck runs; a green precheck changes nothing here.
    check_shape(compiled, setup['angle_count'])
    negative = dict(negative_controls(compiled), mirror_closure=closure_control())
    dense = dense_reducer_probe()
    audits = [[audit_raster(r) for r in group] for group in compiled]
    audits_count = sum(n for group in audits for _, n in group)
    report = {}
    for (label, cap), group in zip(LOCAL, compiled, strict=True):
        counts = raster_union(group, cap)
        report[label] = dict(counts, **local_bounds(counts, group[0].pose, pl, ph))
    candidate_total = sum(m['candidate_rows'] for m in report.values())
    need(candidate_total <= FULL_ROWS, 'Total full-track candidate cap exceeded')
    # Stage B: one global union over every pose of both halves, deduped across
    # rotations. Only this N can carry the .024384 miss bound; per-segment areas
    # above are red-line checks and must never be summed.
    flat = [r for group in compiled for r in group]
    need(len(flat) == POSES, 'Global union pose count mismatch')
    whole = raster_union(flat, FULL_ROWS, mirror=True)
    need(whole['row_buckets'] <= MAX_Y_BUCKETS, 'Global y bucket cap exceeded')
    print(json.dumps({'scope': 'full B480 motion: 32 rotations times s=16 plus one slide, one global union; not an f bound and not a certified sweep area',
                      'source_sha256': sha, 'seed': 0, 'q': Q, 'samples_per_rotation': S+1,
                      'segments': report, 'candidate_total': candidate_total, 'negative_controls': negative,
                      'audited_rows': audits_count,
                      'interior_rotation_witnesses': [audits[24][8][0], audits[31][8][0]],
                      'global_union': whole, 'global_miss_bound': '0.024384 (64*0.000381, slides subsumed)',
                      'poses_union': len(flat),
                      'dense_reducer_probe': dense, 'setup': setup,
                      'budget_judgment': budget_judgment(setup, list(report.values()), dense,
                                                        whole['candidate_rows']),
                      'elapsed_ms': (now()-t0)/10**6,
                      'peak_rss_kib': resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}, indent=2))


if __name__ == '__main__':
    main()

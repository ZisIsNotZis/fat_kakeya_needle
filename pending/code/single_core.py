"""Portable core-affinity / niceness probe for the protocol-A single-core gate.

Protocol A requires one core at nice 10 because CPU seconds are the x-axis:
a cell sharing a core with other work bills more wall time for the same search,
so B would no longer mean the same thing. On POSIX both facts are readable
(os.sched_getaffinity, os.getpriority). Windows has neither API and offers no
way to lower priority below normal for the current process in the stdlib.

The gate must therefore stay LOUD: it reports 'unverified' rather than
silently passing, so any cell produced on such a host is marked as not
protocol-A-equivalent instead of being ranked with the frozen grid.
"""
from __future__ import annotations

import os
import sys


def core_probe():
    """Return (status, detail). status in {'single', 'multi', 'unknown'}."""
    fn = getattr(os, "sched_getaffinity", None)
    if fn is None:
        return "unknown", "os.sched_getaffinity unavailable on %s" % sys.platform
    n = len(fn(0))
    return ("single" if n == 1 else "multi"), "affinity count=%d" % n


def nice_probe():
    """Return (value_or_None, detail)."""
    fn = getattr(os, "getpriority", None)
    if fn is None or not hasattr(os, "PRIO_PROCESS"):
        return None, "os.getpriority unavailable on %s" % sys.platform
    return fn(os.PRIO_PROCESS, 0), "getpriority ok"


def record():
    """Non-raising probe, for the environment record written into every cell."""
    cores, cores_detail = core_probe()
    nice, nice_detail = nice_probe()
    fn = getattr(os, "sched_getaffinity", None)
    return {"affinity_status": cores, "affinity_detail": cores_detail,
            "affinity_count": (len(fn(0)) if fn is not None else None),
            "nice": nice, "nice_detail": nice_detail,
            "protocol_a_equivalent": (cores == "single" and nice is not None
                                      and nice >= 10)}


def gate(allow_unverified=False):
    """Protocol-A admission. Returns a record; raises on a provable violation.

    - POSIX: unchanged semantics (must be exactly 1 core and nice >= 10).
    - Windows/other: cannot be verified, so the cell is admitted only when the
      caller explicitly opts in, and the record says so. Cells admitted this
      way are NOT protocol-A-equivalent.
    """
    rec = record()
    cores, cores_detail = rec["affinity_status"], rec["affinity_detail"]
    nice = rec["nice"]
    if cores == "multi":
        raise SystemExit("run externally on one core with nice -n 10 and a wall timeout")
    if cores == "single" and (nice is None or nice < 10):
        raise SystemExit("run externally on one core with nice -n 10 and a wall timeout")
    if cores == "unknown" and not allow_unverified:
        raise SystemExit(
            "cannot verify single-core/nice-10 on %s (%s); pass "
            "--allow-unverified-affinity to run anyway -- such cells are NOT "
            "protocol-A-equivalent and must not be pooled with the frozen grid"
            % (sys.platform, cores_detail))
    return rec

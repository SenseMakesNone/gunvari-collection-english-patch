"""Match JP collection files with their US PS1 counterparts and measure differences."""
import os
import re
import sys
import numpy as np

W = sys.argv[1]


def tree(d):
    r = {}
    for base, _, fs in os.walk(os.path.join(W, d)):
        for f in fs:
            r[f.upper()] = os.path.join(base, f)
    return r


def cmp(a, b):
    a = np.fromfile(a, np.uint8)
    b = np.fromfile(b, np.uint8)
    n = min(len(a), len(b))
    diff = int((a[:n] != b[:n]).sum())
    return len(a), len(b), diff


for jd, ud in (("jp/G1DATA", "pb1"), ("jp/G2DATA", "pb2"), ("jp/G4DATA", "tc")):
    j, u = tree(jd), tree(ud)
    same, changed, only = [], [], []
    for name, p in sorted(j.items()):
        if name.endswith(".GCM"):
            continue
        cands = [name]
        if jd.endswith("G1DATA"):
            cands.append(re.sub("^STGDAT", "STAGE", name))
        q = next((u[c] for c in cands if c in u), None)
        if not q:
            only.append((name, os.path.getsize(p)))
            continue
        la, lb, d = cmp(p, q)
        (same if la == lb and d == 0 else changed).append((name, la, lb, d))
    print(f"\n##### {jd} vs {ud}: identical {len(same)}, changed {len(changed)}, JP only {len(only)}")
    for c in changed:
        print("  chg %-14s jp=%8d us=%8d diffbytes=%8d (%.1f%%)" % (*c, 100 * c[3] / min(c[1], c[2])))
    print("  JP only:", only)

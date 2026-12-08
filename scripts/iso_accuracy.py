"""Compute at full accuracy (analysis-only, not part of analyze.py): per router checkpoint, the lowest
measured FLOP fraction whose id accuracy is within TOL of that router model's own full-compute accuracy
(`evaluate.py --mode full` on the router checkpoint). Paired by seed, B - D > 0 means the mHC router
needs less compute. Usage: python scripts/iso_accuracy.py RESULTS_DIR ROUTERFULL_DIR PENALTY
"""
import json, glob, re, sys
res, rf, pen = sys.argv[1], sys.argv[2], sys.argv[3]
TOL = 0.01
COLLAPSE = 0.10  # router model's full-compute acc this far below its backbone: training collapsed, skip
ref = {}
for f in glob.glob(f"{rf}/*_pen{pen}_full.json"):
    m = re.match(r"([BD])_s(\d+)_", f.split('/')[-1]); ref[(m[1], int(m[2]))] = json.load(open(f))["results"][0]["splits"]["id"]
bb = {}
for c in "AC":
    for f in glob.glob(f"{res}/{c}_s*_full.json"):
        bb[(c, int(re.search(r"_s(\d+)_", f)[1]))] = json.load(open(f))["results"][0]["splits"]["id"]
rows = {}
for cell, b in (("B", "A"), ("D", "C")):
    for (c, s) in sorted(k for k in ref if k[0] == cell):
        fs = glob.glob(f"{res}/{cell}_s{s}_pen{pen}_hard.json")
        if not fs: continue
        pts = [(r["flops_frac"], r["splits"]["id"]) for r in json.load(open(fs[0]))["results"]]
        ok = [p for p in pts if p[1] >= ref[(cell, s)] - TOL]
        if bb.get((b, s)) is not None and ref[(cell, s)] < bb[(b, s)] - COLLAPSE:
            print(f"skip {cell}_s{s}: router model full-compute acc {ref[(cell, s)]:.3f} vs backbone {bb[(b, s)]:.3f} (collapsed)")
            continue
        rows[(cell, s)] = (bb.get((b, s)), ref[(cell, s)], min(ok)[0] if ok else float("nan"))
seeds = sorted({s for _, s in rows})
print("seed | A / C backbone | B / D router-full | B minFLOPs | D minFLOPs | B-D")
ds = []
for s in seeds:
    if ("B", s) in rows and ("D", s) in rows:
        B, D = rows[("B", s)], rows[("D", s)]; ds.append(B[2] - D[2])
        print(f"{s} | {B[0]:.3f} / {D[0]:.3f} | {B[1]:.3f} / {D[1]:.3f} | {B[2]:.3f} | {D[2]:.3f} | {B[2]-D[2]:+.3f}")
import statistics as st
if ds: print(f"mean B-D {st.mean(ds):+.3f}  sd {st.stdev(ds) if len(ds)>1 else float('nan'):.3f}  n={len(ds)}  positive {sum(d>0 for d in ds)}/{len(ds)}")

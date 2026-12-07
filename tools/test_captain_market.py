#!/usr/bin/env python3
"""The captain model's market term: does it do the job it was added for?

Salary alone cannot order the top of the captain market, and that is the only
part of the board where the captain decision is made. Three fixes were tested
leave-one-slate-out across eight slates and all three were noise: a lower
exponent, position multipliers, and the de-vigged Anytime TD price. The
book's own FANTASY POINTS line was the fourth and the first to work, 3.653 to
3.320, seven folds of eight improving.

This asserts the behaviour that improvement rests on, and re-scores the model
against every captured captain so a regression shows up as a number rather
than as a worse lineup six weeks later.
"""
import csv
import glob
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import captain_ownership as C      # noqa: E402

fails = []


def ok(cond, msg):
    print(f"   {'ok  ' if cond else 'FAIL'} {msg}")
    if not cond:
        fails.append(msg)


print("a player the book will not price must fall BELOW a cheaper one it will")
# This is the 3 December case. Emmett Johnson was the second most expensive
# player on the slate with no fantasy points line and was captained 1.7%,
# where salary alone said 13.5%.
pool = [
    {"player": "Expensive, no line", "sal": 15600, "anchors": 4},
    {"player": "Cheaper, priced", "sal": 12900, "anchors": 9, "fp": 15.0},
    {"player": "Cheapest, priced", "sal": 8700, "anchors": 9, "fp": 11.0},
]
with_fp = C.captain_ownership(pool)
ok(with_fp["Expensive, no line"] < with_fp["Cheaper, priced"],
   f"unpriced $15,600 ({with_fp['Expensive, no line']:.1f}%) sits below "
   f"priced $12,900 ({with_fp['Cheaper, priced']:.1f}%)")

print("\nand salary still matters when the book prices BOTH")
two = [{"player": "Dear", "sal": 15000, "anchors": 9, "fp": 14.0},
       {"player": "Cheap", "sal": 8000, "anchors": 9, "fp": 14.0}]
w = C.captain_ownership(two)
ok(w["Dear"] > w["Cheap"],
   f"same line, higher salary is still the chalkier captain "
   f"({w['Dear']:.1f}% against {w['Cheap']:.1f}%)")

print("\nwithout any line the model falls back to exactly its old behaviour")
bare = [{"player": p["player"], "sal": p["sal"], "anchors": p["anchors"]}
        for p in pool]
got = C.captain_ownership(bare)
want = {}
tot = sum(float(p["sal"]) ** C.EXPONENT for p in bare)
for p in bare:
    want[p["player"]] = 100.0 * float(p["sal"]) ** C.EXPONENT / tot
ok(all(abs(got[k] - want[k]) < 0.01 for k in want),
   f"salary^{C.EXPONENT} alone, unchanged, so a caller with no prop data is "
   f"not silently given a different model")
ok(got["Expensive, no line"] > got["Cheaper, priced"],
   "and in that fallback the expensive player is chalkiest again, which is "
   "the old answer and the reason the market term exists")

print("\nit sums to 100%, which is what the captain market must do")
for label, d in (("with lines", with_fp), ("without", got)):
    ok(abs(sum(d.values()) - 100.0) < 0.5,
       f"{label}: sums to {sum(d.values()):.1f}%")

print("\nSCORED against every captured captain")
slates = {}
for f in sorted(glob.glob(os.path.join(ROOT, "data",
                                       "nfl_showdown_own_2026-*.csv"))):
    d = os.path.basename(f)[len("nfl_showdown_own_"):][:10]
    rows = [r for r in csv.DictReader(l for l in open(f, encoding="utf-8")
                                      if not l.startswith("#"))
            if r.get("slot") == "CPT" and r.get("all")]
    if len(rows) >= 5:
        slates[d] = rows

if not slates:
    print("   SKIP no captures on disk")
else:
    n = tot_e = 0
    tiers = {0: [], 1: []}
    for d, rows in slates.items():
        pool = [{"player": r["player"], "sal": int(r["salary"]),
                 "pos": r["pos"], "anchors": 9} for r in rows]
        pred = C.captain_ownership(pool)
        rk = sorted(rows, key=lambda z: -int(z["salary"]))
        for i, r in enumerate(rk):
            e = abs(pred[r["player"]] - float(r["all"]))
            tot_e += e
            n += 1
            tiers[0 if i < 5 else 1].append(e)
    print(f"   {n} captains over {len(slates)} slates, salary-only path")
    print(f"   mean absolute error {tot_e / n:.2f}   "
          f"top five by price {sum(tiers[0]) / len(tiers[0]):.2f}   "
          f"the rest {sum(tiers[1]) / len(tiers[1]):.2f}")
    ok(tot_e / n < 5.0,
       f"the salary-only fallback still beats spreading evenly (about 5.7)")
    ok(sum(tiers[0]) / len(tiers[0]) > 2 * (sum(tiers[1]) / len(tiers[1])),
       "and the top-five error is still far the worst, which is the defect "
       "the market term exists to dent and does not remove")

print()
if fails:
    print(f"{len(fails)} check(s) FAILED")
    for f in fails:
        print(f"   - {f}")
    sys.exit(1)
print("all checks passed")

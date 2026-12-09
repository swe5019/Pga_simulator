#!/usr/bin/env python3
"""Does joint scoring actually see correlation that additive scoring cannot?

The 7 December loss is the reason this matters. The old enumerator ranked a
lineup by SUMMING each player's share of simulated winning lineups. Seattle
beat Dallas 36-10; Charbonnet scored 29.50 and Smith-Njigba 5.20, which is
one fact seen twice, because a team running away on the ground is not
throwing. A rule that adds marginals cannot represent that, so it built the
two together.

A lineup's MEAN is exactly the sum of its players' means, by linearity, so
ranking by mean IS the additive rule. The whole value of joint scoring is
therefore in what the mean cannot see: the shape of the joint distribution.
These tests construct cases where the two must disagree and check that they
do, in the right direction.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import build_showdown_lineup as B      # noqa: E402

fails = []


def ok(cond, msg):
    print(f"   {'ok  ' if cond else 'FAIL'} {msg}")
    if not cond:
        fails.append(msg)


print("the arithmetic: 1.5x the captain plus the five flex, trial by trial")
# six players, three trials, deliberately uneven so a bug cannot hide
scores = np.array([
    [10.0, 20.0, 30.0],      # 0, the captain
    [1.0, 2.0, 3.0],
    [1.0, 1.0, 1.0],
    [0.0, 5.0, 0.0],
    [2.0, 2.0, 2.0],
    [4.0, 0.0, 4.0],
], dtype=np.float32)
combos = np.array([[1, 2, 3, 4, 5]], dtype=np.int32)
got = B.lineup_scores(scores, 0, combos)[0]
want = np.array([1.5 * 10 + 8, 1.5 * 20 + 10, 1.5 * 30 + 10], dtype=np.float32)
ok(np.allclose(got, want),
   f"per-trial totals {got.tolist()} match {want.tolist()}")

print("\nTHE CASE THAT MATTERS: two players who cannot both go off")
# Anti-correlated pair, identical means. A back and a passing game on the
# same team: one world has the run, the other has the pass, never both.
T = 20000
rng = np.random.default_rng(7)
flip = rng.random(T) < 0.5
runner = np.where(flip, 40.0, 0.0)
passer = np.where(flip, 0.0, 40.0)
steady = np.full(T, 20.0)
# three ways to fill two slots, all with identical total mean of 40
pool = np.vstack([runner, passer, steady, steady.copy()]).astype(np.float32)
pair_anti = pool[[0, 1]].sum(axis=0)        # the run AND the pass
pair_safe = pool[[2, 3]].sum(axis=0)        # two steady players
ok(abs(pair_anti.mean() - pair_safe.mean()) < 0.5,
   f"both pairs have the same mean ({pair_anti.mean():.1f} and "
   f"{pair_safe.mean():.1f}), so the ADDITIVE rule cannot tell them apart")

# A tournament needs a big number, not an average one, and this is the
# sharpest version of the point: perfect anti-correlation makes the SUM
# CONSTANT. One of them always fires and the other never does, so the pair
# lands on exactly 40 in every single world and has no upside whatsoever.
# That is the shape of Charbonnet plus Smith-Njigba on 7 December.
for target in (45.0, 60.0):
    a = float((pair_anti >= target).mean())
    s = float((pair_safe >= target).mean())
    print(f"      P(>= {target:.0f}): anti-correlated {100*a:.1f}%, "
          f"steady {100*s:.1f}%")
ok(pair_anti.std() < 0.01,
   f"the anti-correlated pair's total has standard deviation "
   f"{pair_anti.std():.3f}: it is the SAME NUMBER every week")
ok(float((pair_anti >= 45).mean()) == 0.0,
   "so it never once reaches a winning-level score, despite containing a "
   "player who scores 40 half the time")

print("\nand the mirror: two players who go off TOGETHER")
both = np.where(flip, 40.0, 0.0)
pair_pos = np.vstack([both, both]).sum(axis=0)       # perfectly correlated
ok(abs(pair_pos.mean() - pair_safe.mean()) < 0.5,
   f"same mean again ({pair_pos.mean():.1f}), still invisible to the "
   f"additive rule")
hi = float((pair_pos >= 60).mean())
lo = float((pair_safe >= 60).mean())
print(f"      P(>= 60): correlated {100*hi:.1f}%, steady {100*lo:.1f}%")
ok(hi > lo,
   f"at a winning-level target the correlated pair reaches it {100*hi:.0f}% "
   f"of the time against {100*lo:.0f}%, which is the whole reason to stack")

print("\nso the ordering by P and the ordering by MEAN are different orderings")
means = [pair_anti.mean(), pair_safe.mean(), pair_pos.mean()]
probs = [(pair_anti >= 60).mean(), (pair_safe >= 60).mean(),
         (pair_pos >= 60).mean()]
ok(max(means) - min(means) < 0.5 and max(probs) - min(probs) > 0.2,
   f"three pairs within {max(means)-min(means):.2f} of each other on mean "
   f"span {100*(max(probs)-min(probs)):.0f} points of probability")

print("\nthe tool keeps ownership OUT of the score")
src = open(os.path.join(HERE, "build_showdown_lineup.py"), encoding="utf-8").read()
ok("p = (tot >= target).mean(axis=1)" in src,
   "the score is a probability from the simulated draws")
ok("rows.append((float(p[k])" in src,
   "and it is that probability the ranking sorts on, not ownership")
ok("own >= args.own_lo" in src and "own <= args.own_hi" in src,
   "ownership enters only as a band constraint, which is how PROCESS.md "
   "says to use it")

print()
if fails:
    print(f"{len(fails)} check(s) FAILED")
    for f in fails:
        print(f"   - {f}")
    sys.exit(1)
print("all checks passed")

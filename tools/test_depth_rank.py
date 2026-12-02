#!/usr/bin/env python3
"""Depth rank must not be held by a player the book has stopped pricing.

Rank 1 is not cosmetic: the quarterback correlation in build_projections.py is
induced around it,

    qbs = [p for p in players if p["pos"] == "QB" and p["rank"] == 1]

so a rank-1 quarterback who is not on the team leaves the real starter with no
correlation to his own pass catchers, and a stack built on him is missing the
only thing a stack is for. That is what happened to Pittsburgh: Aaron Rodgers
started ten games, was released, and kept rank 1 with zero betting lines while
Mason Rudolph carried 38.

The opposite failure is just as easy. Midweek the median priced player holds
about five lines and most genuine starters hold none yet, so "any line beats
no line" demotes real starters behind backups carrying one stray price. Both
directions are tested here.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
DATA = os.path.join(os.path.dirname(HERE), "data")

import build_projections as B   # noqa: E402

fails = []


def ok(cond, msg):
    print(f"   {'ok  ' if cond else 'FAIL'} {msg}")
    if not cond:
        fails.append(msg)


def rank(usage, lines):
    """Re-run the shipped ordering rule on a toy position group.

    usage: {key: season usage}, lines: {key: how many prop lines}
    """
    props = {k: [None] * n for k, n in lines.items() if n}
    lst = [(u, k) for k, u in usage.items()]

    def market_rank(key):
        return 1 if len(props.get(key) or ()) >= B.MIN_LINES_TO_OUTRANK else 0

    priced = [z for z in lst if market_rank(z[1])]
    blank = [z for z in lst if not props.get(z[1])]
    if priced and blank:
        ordered = sorted(lst, key=lambda z: (market_rank(z[1]), z[0]),
                         reverse=True)
    else:
        ordered = sorted(lst, reverse=True)
    return {k: i + 1 for i, (_u, k) in enumerate(ordered)}


print("a released starter loses rank 1 to the man the book actually prices")
r = rank({"rodgers": 400, "rudolph": 120}, {"rodgers": 0, "rudolph": 38})
ok(r["rudolph"] == 1 and r["rodgers"] == 2,
   f"Rudolph {r['rudolph']}, Rodgers {r['rodgers']} (usage 400 vs 120, "
   f"lines 0 vs 38)")

print("\none stray line does NOT unseat a starter, which is the midweek case")
r = rank({"goedert": 300, "ertz": 40}, {"goedert": 0, "ertz": 1})
ok(r["goedert"] == 1,
   f"Goedert stays rank 1 at {r['goedert']} against Ertz on a single line")
r = rank({"loveland": 280, "roush": 30}, {"loveland": 0, "roush": 1})
ok(r["loveland"] == 1, f"Loveland stays rank 1 at {r['loveland']}")

print("\nwith nobody priced at all, usage decides exactly as before")
r = rank({"a": 300, "b": 200, "c": 100}, {"a": 0, "b": 0, "c": 0})
ok(r == {"a": 1, "b": 2, "c": 3}, f"pure usage ordering preserved: {r}")

print("\nwith everybody properly priced, usage decides")
r = rank({"a": 100, "b": 300}, {"a": 30, "b": 25})
ok(r["b"] == 1, f"the heavier-used player leads at {r['b']}, not the "
                f"more-priced one")

print("\nthe threshold sits between a stray line and a real market")
ok(2 <= B.MIN_LINES_TO_OUTRANK <= 20,
   f"MIN_LINES_TO_OUTRANK is {B.MIN_LINES_TO_OUTRANK}: above a stray price, "
   f"below a full book")

print("\nand on the live file, no rank 1 is unpriced while a team mate is "
      "properly priced")
path = os.path.join(DATA, "nfl_projections.json")
if not os.path.exists(path):
    print("   SKIP no nfl_projections.json on disk")
else:
    rows = json.load(open(path, encoding="utf-8"))["players"]
    groups = {}
    for p in rows:
        if p["pos"] != "DST":
            groups.setdefault((p["team"], p["pos"]), []).append(p)
    bad = []
    for (team, pos), lst in groups.items():
        lst.sort(key=lambda p: p.get("rank") or 99)
        top = lst[0]
        if top.get("anchors"):
            continue
        # anchors are the de-vigged survivors, so a well-anchored team mate
        # under an unanchored leader is the pattern this guards against
        for q in lst[1:]:
            if len(q.get("anchors") or []) >= 5:
                bad.append(f"{team} {pos}: {top['player']} leads "
                           f"{q['player']} ({len(q['anchors'])} anchors)")
                break
    ok(not bad, f"{len(bad)} such position group(s)"
                + ("" if not bad else ": " + "; ".join(bad[:4])))

print()
if fails:
    print(f"{len(fails)} check(s) FAILED")
    for f in fails:
        print(f"   - {f}")
    sys.exit(1)
print("all checks passed")

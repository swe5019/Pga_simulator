#!/usr/bin/env python3
"""The market gate: once the book has priced a game, no market means not playing.

Davis Allen went on injured reserve after playing in week 12 and every existing
guard missed him. A player on IR drops OFF the weekly practice report rather
than appearing on it, so the ruled-out rule had nothing to read; and because he
played in the latest completed week, the "gone quiet for two weeks" rule had
not reached him. He kept a 4.0 point projection at the $200 minimum, which to a
solver is free salary, and he appeared in 13.9% of winning lineups.

The gate has to fail in BOTH directions, so both are tested: it must remove a
player the book will not price once the book has clearly priced the game, and
it must remove nobody at all before the book has turned up, which is the state
a midweek build of a Sunday showdown is in.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import discover_showdown as ds      # noqa: E402

fails = []


def ok(cond, msg):
    print(f"   {'ok  ' if cond else 'FAIL'} {msg}")
    if not cond:
        fails.append(msg)


TRIALS = 50


def slate(players):
    return {"name": "Showdown (AAA @ BBB)", "dg": "1", "players": players}


def P(n, pos, tm, sal):
    return {"n": n, "pos": pos, "tm": tm, "sal": sal}


def build(players, anchor_map):
    """Run the real build_pool with a simulation that covers everybody."""
    from enrich_props import nrm
    sims = {}
    for p in players:
        key = f"dst_{p['tm']}" if p["pos"] == "DST" else nrm(p["n"])
        sims[key] = np.full(TRIALS, 5.0)
    anchors = {nrm(k): v for k, v in anchor_map.items()}
    return ds.build_pool(slate(players), sims, anchors, {}, trials=TRIALS)


# A realistically priced game: plenty of players carry markets, one does not.
priced_roster = [P(f"Starter {i}", "WR", "AAA" if i % 2 else "BBB", 6000)
                 for i in range(14)]
priced_anchors = {f"Starter {i}": 20 for i in range(14)}

print("a player the book will not price is removed once the game is priced")
players = priced_roster + [P("Davis Allen", "TE", "BBB", 200)]
pool, teams = build(players, priced_anchors)
names = [p["name"] for p in pool]
ok("Davis Allen" not in names,
   f"the unpriced player is out of a {len(pool)} man pool")
ok(len(pool) == 14, f"everyone the book priced is kept ({len(pool)} of 14)")

print("\nand an expensive one is removed just the same, since salary is not the test")
players = priced_roster + [P("Davante Adams", "WR", "AAA", 9600)]
pool, _ = build(players, priced_anchors)
ok("Davante Adams" not in [p["name"] for p in pool],
   "a $9,600 player with no market is out, not just a $200 one")

print("\nBEFORE the book turns up, nobody is excluded")
thin = [P(f"Starter {i}", "WR", "AAA" if i % 2 else "BBB", 6000) for i in range(6)]
pool, _ = build(thin + [P("Davis Allen", "TE", "BBB", 200)],
                {"Starter 0": 20, "Starter 1": 20})
ok("Davis Allen" in [p["name"] for p in pool],
   f"with only 2 priced players the gate stays off and the pool keeps all "
   f"{len(pool)}")
ok(ds.MIN_PRICED_FOR_GATE == 12,
   f"the gate turns on at {ds.MIN_PRICED_FOR_GATE} priced players, below the "
   f"20 to 25 a real game shows and above a slate the book has ignored")

print("\ndefences are exempt, because they never carry player props")
players = priced_roster + [P("Bears", "DST", "AAA", 4000)]
pool, _ = build(players, priced_anchors)
ok("Bears" in [p["name"] for p in pool],
   "a defence survives with zero anchors")

print("\nkickers are left to their own model rather than this gate")
players = priced_roster + [P("Some Kicker", "K", "AAA", 4800)]
pool, _ = build(players, priced_anchors)
ok("Some Kicker" in [p["name"] for p in pool],
   "a kicker with a simulated score is kept here; kicker_model refuses the "
   "ones the book ignores, and does it with the kicking points market rather "
   "than with anchor counts")

print("\nwithout an anchor map nothing is excluded, so a caller that cannot "
      "see the evidence does not act on it")
pool, _ = build(priced_roster + [P("Davis Allen", "TE", "BBB", 200)], {})
ok("Davis Allen" in [p["name"] for p in pool],
   f"no anchors supplied means no gate, pool keeps all {len(pool)}")

print("\nthe live file no longer carries a player the book will not price")
import json      # noqa: E402
path = os.path.join(os.path.dirname(HERE), "data", "nfl_showdown_scenarios.json")
if not os.path.exists(path):
    print("   SKIP no showdown scenarios on disk")
else:
    doc = json.load(open(path, encoding="utf-8"))
    bad = []
    for sl in doc.get("slates", []):
        for r in sl.get("flex", []):
            if r["pos"] not in ("DST", "K") and r["sal"] <= 1000 \
                    and (r.get("pFlex") or 0) > 0.05:
                bad.append(f"{r['player']} (${r['sal']}, "
                           f"{100 * r['pFlex']:.1f}% of winners)")
    ok(not bad,
       "no minimum priced player is winning more than 5% of lineups"
       + ("" if not bad else ": " + "; ".join(bad)))

print()
if fails:
    print(f"{len(fails)} check(s) FAILED")
    for f in fails:
        print(f"   - {f}")
    sys.exit(1)
print("all checks passed")

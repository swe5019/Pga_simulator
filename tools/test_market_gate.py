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


def build(players, anchor_map, volume=None):
    """Run the real build_pool with a simulation that covers everybody."""
    from enrich_props import nrm
    sims = {}
    for p in players:
        key = f"dst_{p['tm']}" if p["pos"] == "DST" else nrm(p["n"])
        sims[key] = np.full(TRIALS, 5.0)
    anchors = {nrm(k): v for k, v in anchor_map.items()}
    vol = None if volume is None else {nrm(k): v for k, v in volume.items()}
    return ds.build_pool(slate(players), sims, anchors, {}, trials=TRIALS,
                         volume=vol)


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

print("\nAT THE SALARY FLOOR, a touchdown price alone is not a market")
# The book quotes anyone to score. It quotes receptions and yardage only on a
# player it expects to be used, so at $200 the second kind is the test.
floor_anchors = dict(priced_anchors)
floor_anchors["Nick Kallerup"] = 1           # has a market, so gate one lets him by
players = priced_roster + [P("Nick Kallerup", "TE", "BBB", 200)]
pool, _ = build(players, floor_anchors, volume={"Nick Kallerup": 0})
ok("Nick Kallerup" not in [p["name"] for p in pool],
   "a $200 player with a touchdown price and no usage market is out")

pool, _ = build(players, floor_anchors, volume={"Nick Kallerup": 3})
ok("Nick Kallerup" in [p["name"] for p in pool],
   "the same $200 player WITH a usage market is kept")

print("\nand it is NOT applied above the floor, which is the whole safety margin")
# Chris Rodriguez Jr. carries touchdown lines and nothing else, and he was
# 41.1% owned on 29 November for a 1.37x return: the most correct chalk on the
# slate. A volume rule applied to everyone would have deleted him.
rod = [P("Chris Rodriguez Jr.", "RB", "AAA", 6300)]
pool, _ = build(priced_roster + rod,
                {**priced_anchors, "Chris Rodriguez Jr.": 1},
                volume={"Chris Rodriguez Jr.": 0})
ok("Chris Rodriguez Jr." in [p["name"] for p in pool],
   "a $6,300 starter with only touchdown lines is KEPT, the Goedert lesson")
ok(ds.MIN_SALARY_FOR_VOLUME_GATE <= 2000,
   f"the volume gate stops at ${ds.MIN_SALARY_FOR_VOLUME_GATE:,}, below the "
   f"$2,000 of the cheapest genuine contributor on the slate that broke this")

print("\nwithout a volume map the second gate does nothing, same fail-safe "
      "direction as the first")
pool, _ = build(players, floor_anchors)
ok("Nick Kallerup" in [p["name"] for p in pool],
   "no volume counts supplied means no volume gate")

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

# ------------------------------------------------------------------
# The same rule on the MAIN slate, where it is gated per TEAM rather than per
# slate, because books post game by game and a slate-wide test would delete
# real starters on a Tuesday.
# ------------------------------------------------------------------
print("\nmain slate: the rule is per team, and sits in the measured gap")
import build_nfl_slate as B     # noqa: E402
ok(2 <= B.MIN_PRICED_PER_TEAM <= 10,
   f"MIN_PRICED_PER_TEAM is {B.MIN_PRICED_PER_TEAM}: below the 10 to 14 a "
   f"priced team shows, above the nothing a Tuesday shows")


def gated(noMarket, team_priced):
    """The shipped condition, isolated."""
    return bool(noMarket) and team_priced >= B.MIN_PRICED_PER_TEAM


ok(gated(True, 13), "no market on a team with 13 priced is gated")
ok(not gated(True, 2),
   "no market on a team with 2 priced is NOT gated, which is the Tuesday case "
   "that would otherwise have deleted Barkley and Goedert")
ok(not gated(False, 13), "a player with a market is never gated")

print("")
print("the live board: nothing with a projection is unpriced on a priced team")
bpath = os.path.join(os.path.dirname(HERE), "data", "nfl_slate_board.json")
ppath = os.path.join(os.path.dirname(HERE), "data", "nfl_projections.json")
if not (os.path.exists(bpath) and os.path.exists(ppath)):
    print("   SKIP no board on disk")
else:
    import collections       # noqa: E402
    board = json.load(open(bpath, encoding="utf-8"))
    projs = json.load(open(ppath, encoding="utf-8"))["players"]
    priced = collections.Counter(
        q["team"] for q in projs if q["pos"] != "DST" and (q.get("anchors") or []))
    bad = [r for r in board["players"]
           if r["pos"] != "DST" and r.get("proj") is not None
           and r.get("noMarket") and priced.get(r["team"], 0) >= B.MIN_PRICED_PER_TEAM]
    ok(not bad,
       f"{len(bad)} such player(s)"
       + ("" if not bad else ": " + ", ".join(f"{r['player']} ({r['team']})"
                                              for r in bad[:5])))
    withproj = [r for r in board["players"] if r.get("proj") is not None]
    ok(len(withproj) > 150,
       f"the board still carries {len(withproj)} projected players, so the "
       f"gate has not emptied it")
    # A count would depend on how many games the slate has; the share does
    # not. Anyone expensive enough to matter is priced by the book, so the
    # gate should essentially never reach them.
    hi = [r for r in board["players"] if r["sal"] >= 7000 and r["pos"] != "DST"]
    kept = [r for r in hi if r.get("proj") is not None]
    share = len(kept) / max(len(hi), 1)
    ok(share >= 0.9,
       f"{len(kept)} of {len(hi)} players priced $7,000 or more keep a "
       f"projection ({share:.0%}, must stay at or above 90%)")
    # An expensive player losing his market is normally a bug. It is NOT a
    # bug when the injury report already says he may not play: the book
    # pulling his lines is then the market agreeing, and dropping him is
    # exactly what the gate is for. On 13 December Jahmyr Gibbs was $9,700,
    # doubtful with an ankle, and unpriced, and this check failed on a
    # correct removal. A test that goes red every time a star is a late
    # scratch teaches people to ignore it.
    try:
        with open(os.path.join(os.path.dirname(HERE), "data",
                               "nfl_injuries.json"),
                  encoding="utf-8") as fh:
            hurt = {ds.nrm(p["n"]) for p in json.load(fh)["players"]
                    if p.get("status") in ("out", "doubt")}
    except Exception:                                      # noqa: BLE001
        hurt = set()
    gated_hi = [r for r in hi if r.get("proj") is None and r.get("noMarket")]
    unexplained = [r for r in gated_hi if ds.nrm(r["player"]) not in hurt]
    excused = [r for r in gated_hi if ds.nrm(r["player"]) in hurt]
    if excused:
        print(f"   note  the gate dropped {len(excused)} expensive player(s) "
              f"the injury report already flags, which is correct: "
              + ", ".join(r["player"] for r in excused[:4]))
    ok(not unexplained,
       f"the gate removed {len(unexplained)} expensive player(s) with "
       f"NOTHING on the injury report to explain it"
       + ("" if not unexplained else ": "
          + ", ".join(r["player"] for r in unexplained[:4])))

print()
if fails:
    print(f"{len(fails)} check(s) FAILED")
    for f in fails:
        print(f"   - {f}")
    sys.exit(1)
print("all checks passed")

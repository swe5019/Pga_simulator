#!/usr/bin/env python3
"""
build_structured_lineup.py — build to the structure, not to the projection.

WHY THIS IS NOT THE OPTIMIZER
The optimizer maximises points under a salary cap, which is what every other
optimizer on the slate also does, so it lands on the lineups everybody else
lands on. This builds to the three structural rules that have actually been
measured against real contests, and only then maximises inside them:

  THREE OR MORE DEEP IN ONE GAME. The best entry in a simulated field is four
  or more deep 40.5% of the time against 10.2% for the unconstrained optimum
  (compare_winner_shapes.py). All three main-slate winners on file cleared
  three: GB/NE x4 on 8 Nov, DAL/TEN x3 on 22 Nov, BAL/HOU x3 on 29 Nov. The
  default is 3 rather than 4 because 4 would have refused two of the three.

  RARE, WHICH IS NOT THE SAME AS LOW-OWNED. An earlier version of this file
  capped total ownership at 110% on the strength of one winner at 90.6%. That
  was wrong and the cap would have refused the 22 November winner outright at
  161.4%. The three winners run 90.6%, 161.4% and 109.5%: summed ownership is
  noise. What they share is being impossible to duplicate, and duplication is
  driven by the product of the ownerships, not the sum. Swapping one 4.8%
  running back for a 41.1% one multiplies the expected copies by 8.6; swapping
  a 12.8% quarterback for a 19.4% one multiplies them by 1.5. So the ownership
  cap is left loose and a RARITY FLOOR does the real work. See rarity().

  CHEAP CORRELATION. Take the unowned piece of the stacked game rather than
  the obvious bring-back. Darren Waller was 0.7% owned at $3,300 for 23.00
  points and 6.86x measured winner leverage on 8 November.

The objective inside those constraints is CEILING, not mean. A tournament pays
the top of the distribution and the mean is what the field is already pricing.

WHAT IT DOES NOT DO
It does not pick the game for you on any claim of skill. The leverage ordering
scored -0.01 against 8 November, so the game is enumerated rather than ranked:
every game is tried as the stack and the results are reported per game, for you
to choose on your own read.

USAGE
  python tools/build_structured_lineup.py [--stack 3] [--min-rarity 9] [--top 5]
"""
import argparse
import json
import math
import os
import random
import sys
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")

CAP = 50_000
MAX_PER_TEAM = 8
SLOTS = ("QB", "RB", "RB", "WR", "WR", "WR", "TE", "FLEX", "DST")
FLEX_OK = ("RB", "WR", "TE")


def log(*a):
    print(*a, flush=True)


def game_of(p):
    return "/".join(sorted((p["team"], p.get("opp") or "?")))


def load_pool():
    with open(os.path.join(DATA, "nfl_slate_board.json"), encoding="utf-8") as f:
        board = json.load(f)
    pool = []
    for p in board["players"]:
        own = (p.get("own") or {}).get("mme")
        if p.get("proj") is None or own is None or not p.get("sal"):
            continue
        if not p.get("opp"):
            continue
        pool.append({
            "player": p["player"], "pos": p["pos"], "team": p["team"],
            "opp": p["opp"], "sal": p["sal"], "own": own,
            "proj": p["proj"], "ceil": p.get("ceil") or p["proj"],
            "game": game_of(p),
            # No market behind him, so his low ownership is an artifact of the
            # role prior rather than a fact about the crowd.
            "noMarket": bool(p.get("noMarket")),
        })
    return board, pool


# A defence and the offence it is playing against want opposite things. A
# lineup holding both is betting against itself, and an optimiser that only
# sees means will build one happily, because nothing in a mean says two players
# cannot both do well. The 8 November winner had Kansas City's defence beside
# Kenneth Walker, a Kansas City running back, which is the right version: same
# side, and they rise together when the team leads and runs the ball.
MAX_OPPOSING_SKILL_WITH_DST = 1

# Two running backs from the same team share one pool of carries, so they are
# negatively correlated and cannot both go off. A builder that only reads means
# will happily take a whole backfield, because nothing in a mean forbids it.
MAX_RB_PER_TEAM = 1

# Ownership to assume for a player with no betting market, in place of the
# number the model produced. High enough that he is never selected FOR being
# unowned, low enough that he can still be chosen on ceiling alone.
NO_MARKET_OWN_FLOOR = 15.0


def rarity(sel):
    """How hard this lineup is to duplicate, as -log10 of the product of its
    ownerships. Higher is rarer; each point is a factor of ten.

    Measured on the three main-slate winners on file: 11.08, 9.05, 8.98. On
    29 November the nine most-owned players score 4.92 and a roster-legal
    chalk build scores about 5.9, so the winners sit three to six factors of
    ten rarer than the chalk. A floor of 9 is the winners' own range.

    Read it as an ORDERING, not a probability. Multiplying ownerships assumes
    entries are drawn independently and they are not, because everybody stacks
    the same games, so the absolute number is far too optimistic for everyone.
    What survives the assumption is which of two lineups is harder to copy.
    """
    p = 0.0
    for q in sel:
        p += math.log10(max(q["own"], 0.05) / 100.0)
    return -p


def legal(ids, pool, own_cap, min_rarity=0.0):
    if len(set(ids)) != len(SLOTS):
        return False
    sel = [pool[i] for i in ids]
    if sum(p["sal"] for p in sel) > CAP:
        return False
    if sum(p["own"] for p in sel) > own_cap:
        return False
    if min_rarity and rarity(sel) < min_rarity:
        return False
    t = defaultdict(int)
    for p in sel:
        t[p["team"]] += 1
    if max(t.values()) > MAX_PER_TEAM:
        return False
    rb = defaultdict(int)
    for p in sel:
        if p["pos"] == "RB":
            rb[p["team"]] += 1
    if rb and max(rb.values()) > MAX_RB_PER_TEAM:
        return False
    for d in sel:
        if d["pos"] != "DST":
            continue
        against = sum(1 for p in sel
                      if p["pos"] != "DST" and p["team"] == d["opp"])
        if against > MAX_OPPOSING_SKILL_WITH_DST:
            return False
    return True


def fills_roster(sel):
    """Can these nine players be assigned to the nine DK slots?"""
    need = {"QB": 1, "RB": 2, "WR": 3, "TE": 1, "DST": 1}
    have = defaultdict(int)
    for p in sel:
        have[p["pos"]] += 1
    flex = 0
    for pos, n in need.items():
        if have[pos] < n:
            return False
        if pos in FLEX_OK:
            flex += have[pos] - n
    return flex == 1 and have["QB"] == 1 and have["DST"] == 1


def build_for_game(pool, game, own_cap, stack, rng, iters, min_rarity=0.0):
    """Best lineup we can find that takes `stack` players from `game`."""
    # Skill players only. A defence in the stacked game is not a piece of that
    # game going off, it is a bet on the opposite, so counting it toward the
    # four produced "stacks" that were three skill players and a defence
    # rooting against two of them.
    inside = [i for i, p in enumerate(pool)
              if p["game"] == game and p["pos"] != "DST"]
    outside = [i for i, p in enumerate(pool)
               if p["game"] != game or p["pos"] == "DST"]
    if len(inside) < stack:
        return None
    best = None
    for _ in range(iters):
        # Weight toward ceiling per point of ownership, which is what pushes
        # the build onto the unowned pieces of the game rather than its chalk.
        def weight(i):
            p = pool[i]
            # A player with no betting market is NOT cheap ownership. His
            # number is a guess biased low, so dividing by it manufactures
            # leverage that does not exist. Jefferson scored 23.5 ceiling at a
            # projected 3.1%, which this ratio would have rated above every
            # genuine low-owned piece on the slate, and he was 40% owned.
            own = max(p["own"], 1.0)
            if p["noMarket"]:
                own = max(own, NO_MARKET_OWN_FLOOR)
            return (p["ceil"] / own) * rng.uniform(0.6, 1.4)

        # A game stack is a QUARTERBACK and the players he throws to, plus
        # somebody from the other side. Without that it was choosing whichever
        # four players in the game had the best ceiling per point of ownership,
        # which came back as three running backs who cannot all be fed.
        qbs = [i for i in inside if pool[i]["pos"] == "QB"]
        if not qbs:
            continue
        qb = max(qbs, key=weight)
        mates = [i for i in inside
                 if pool[i]["team"] == pool[qb]["team"]
                 and pool[i]["pos"] in ("WR", "TE")]
        backs = [i for i in inside if pool[i]["team"] != pool[qb]["team"]
                 and pool[i]["pos"] in ("WR", "TE", "RB")]
        if len(mates) < 1 or not backs:
            continue
        mates.sort(key=weight, reverse=True)
        backs.sort(key=weight, reverse=True)
        # QB, then his receivers, then one bring-back from the other side.
        pick = [qb] + mates[:max(1, stack - 2)] + backs[:1]
        pick = list(dict.fromkeys(pick))[:stack]
        if len(pick) < stack:
            pick += [i for i in mates + backs if i not in pick][:stack - len(pick)]
        if len(pick) < stack:
            continue
        rest = sorted(outside, key=weight, reverse=True)
        sel = list(pick)
        # Fill the remaining slots greedily, but never take a player that makes
        # the roster impossible to finish. The old version only capped the
        # positions and let the last slot through unchecked, so a build that
        # had used its nine spots on skill players simply had no room left for
        # a defence; every such attempt was thrown away by fills_roster and on
        # a board with plenty of cheap receivers that was ALL of them, which is
        # why this returned "nothing legal" whatever the ownership cap said.
        NEED = {"QB": 1, "RB": 2, "WR": 3, "TE": 1, "DST": 1}
        MAXP = {"QB": 1, "DST": 1, "RB": 3, "WR": 4, "TE": 2}
        for i in rest:
            if len(sel) == len(SLOTS):
                break
            trial = sel + [i]
            cnt = defaultdict(int)
            for j in trial:
                cnt[pool[j]["pos"]] += 1
            if any(cnt[p] > m for p, m in MAXP.items()):
                continue
            # Still room for everything the roster has not got yet?
            short = sum(max(0, n - cnt[p]) for p, n in NEED.items())
            if short > len(SLOTS) - len(trial):
                continue
            sel = trial
        if len(sel) != len(SLOTS) or not fills_roster([pool[i] for i in sel]):
            continue
        # Repair: while illegal, drop the worst ceiling-per-dollar piece from
        # OUTSIDE the stack and try a cheaper or less owned replacement.
        for _ in range(60):
            if legal(sel, pool, own_cap, min_rarity):
                break
            swappable = [i for i in sel if i not in pick]
            if not swappable:
                break
            worst = min(swappable,
                        key=lambda i: pool[i]["ceil"] / max(pool[i]["sal"], 1))
            opts = [i for i in outside
                    if i not in sel and pool[i]["pos"] == pool[worst]["pos"]
                    and (pool[i]["sal"] < pool[worst]["sal"]
                         or pool[i]["own"] < pool[worst]["own"])]
            if not opts:
                break
            sel[sel.index(worst)] = max(opts, key=lambda i: pool[i]["ceil"])
        if not legal(sel, pool, own_cap, min_rarity) \
                or not fills_roster([pool[i] for i in sel]):
            continue
        # Improve: any single swap that raises ceiling and stays legal.
        improved = True
        while improved:
            improved = False
            for s in list(sel):
                if s in pick:
                    continue
                for alt in outside:
                    if alt in sel or pool[alt]["pos"] != pool[s]["pos"]:
                        continue
                    if pool[alt]["ceil"] <= pool[s]["ceil"]:
                        continue
                    trial = [alt if x == s else x for x in sel]
                    if legal(trial, pool, own_cap, min_rarity) and fills_roster(
                            [pool[i] for i in trial]):
                        sel = trial
                        improved = True
                        break
                if improved:
                    break
        tot = sum(pool[i]["ceil"] for i in sel)
        if best is None or tot > best[0]:
            best = (tot, sorted(sel))
    return best


def show(pool, ids, label):
    sel = sorted((pool[i] for i in ids),
                 key=lambda p: (SLOTS.index(p["pos"]) if p["pos"] in SLOTS else 7))
    g = defaultdict(int)
    for p in sel:
        g[p["game"]] += 1
    log(f"\n{label}")
    log(f"   {'pos':5}{'player':22}{'team':6}{'game':11}{'sal':>7}{'own':>7}"
        f"{'proj':>7}{'ceil':>7}")
    for p in sel:
        log(f"   {p['pos']:5}{p['player'][:21]:22}{p['team']:6}{p['game']:11}"
            f"{p['sal']:>7}{p['own']:>6.1f}%{p['proj']:>7.1f}{p['ceil']:>7.1f}")
    log(f"   {'':5}{'TOTAL':22}{'':6}{'':11}"
        f"{sum(p['sal'] for p in sel):>7}{sum(p['own'] for p in sel):>6.1f}%"
        f"{sum(p['proj'] for p in sel):>7.1f}{sum(p['ceil'] for p in sel):>7.1f}")
    shape = "-".join(str(c) for _, c in
                     sorted(g.items(), key=lambda kv: -kv[1]) if c >= 2)
    log(f"   stack: {shape or 'none'}   "
        + ", ".join(f"{k} x{v}" for k, v in
                    sorted(g.items(), key=lambda kv: -kv[1]) if v >= 2))
    r = rarity(sel)
    cheap = sorted(sel, key=lambda p: p["own"])[:4]
    log(f"   rarity {r:.2f}   (winners on file: 11.08, 9.05, 8.98; "
        f"a chalk build about 5)")
    log("   bought in the cheap slots: "
        + ", ".join(f"{p['player'].split()[-1]} {p['own']:.1f}%" for p in cheap))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--own-cap", type=float, default=165.0)
    ap.add_argument("--stack", type=int, default=3)
    ap.add_argument("--min-rarity", type=float, default=9.0)
    ap.add_argument("--top", type=int, default=5)
    ap.add_argument("--iters", type=int, default=600)
    ap.add_argument("--seed", type=int, default=20261115)
    ap.add_argument("--avoid", default="",
                    help="comma separated players to leave out, for building a "
                         "PORTFOLIO rather than one lineup. Each build is solved "
                         "independently, so they converge on the same best value "
                         "plays and end up sharing them; if the same two players "
                         "are in every lineup and both bust, every lineup dies "
                         "together, which is the one risk entering several "
                         "lineups is supposed to remove.")
    args = ap.parse_args()

    board, pool = load_pool()
    avoid = {a.strip().lower() for a in args.avoid.split(",") if a.strip()}
    if avoid:
        before = len(pool)
        pool = [p for p in pool
                if not any(a in p["player"].lower() for a in avoid)]
        log(f"avoiding {len(avoid)} player(s): {before - len(pool)} removed")
    log(f"slate: {board['slate']['name']}   built {board['built']}")
    log(f"{len(pool)} players with a projection, an ownership and an opponent")
    log(f"structure: {args.stack} deep in one game, rarity at least "
        f"{args.min_rarity:.1f}, total ownership at most {args.own_cap:.0f}%, "
        f"maximising CEILING")

    rng = random.Random(args.seed)
    games = sorted({p["game"] for p in pool})
    out = []
    for g in games:
        r = build_for_game(pool, g, args.own_cap, args.stack, rng,
                           args.iters, args.min_rarity)
        if r:
            out.append((r[0], g, r[1]))
    if not out:
        log("\nnothing legal at this ownership cap; raise --own-cap")
        return 1
    out.sort(reverse=True)

    log("\n" + "=" * 78)
    log(f"BEST BUILD PER STACKED GAME, by ceiling")
    log("=" * 78)
    log(f"   {'game':12}{'ceiling':>9}{'proj':>8}{'own':>8}{'salary':>9}"
        f"{'rarity':>9}")
    for tot, g, ids in out:
        sel = [pool[i] for i in ids]
        log(f"   {g:12}{tot:>9.1f}{sum(p['proj'] for p in sel):>8.1f}"
            f"{sum(p['own'] for p in sel):>7.1f}%{sum(p['sal'] for p in sel):>9,}"
            f"{rarity(sel):>9.2f}")

    for tot, g, ids in out[:args.top]:
        show(pool, ids, f"STACK {g}  —  ceiling {tot:.1f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

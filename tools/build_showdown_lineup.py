#!/usr/bin/env python3
"""
build_showdown_lineup.py — rank showdown lineups JOINTLY, on the simulation's
own correlated draws, instead of by adding up what each player does alone.

WHY THIS EXISTS, and it is a loss rather than a theory.

7 December, DAL at SEA. The lineup this project built captained Zach
Charbonnet, who was the right captain: he scored 29.50, the most on the
slate, and the winning entry captained him too. It then filled the other
five slots with SEATTLE's passing game and scored 79.93 against the winner's
117.57.

The reason is the scoring rule the old enumerator used. It ranked a lineup by
SUMMING each player's share of simulated winning lineups — a MARGINAL
measure. Marginal shares are blind to whether six players can win in the same
world. Seattle won 36-10; Charbonnet's 44.25 and Smith-Njigba's 5.20 are the
same fact seen twice, because a team that runs away on the ground is not
throwing. The winner's six all paid off in that one script: the back
captained, the kicker turning drives into field goals, the defence feeding on
a trailing offence, the tight end on short work, and DALLAS throwing from
behind for 20.90 and 10.82.

Six individually good players is not a lineup. The fix is to stop adding
marginals and start reading the joint distribution that already exists.

WHAT IT DOES INSTEAD
build_pool() hands back, for every player, his simulated score in each of N
correlated trials. A lineup's score in a trial is therefore just

    1.5 x captain[trial]  +  sum of the five flex[trial]

evaluated on the same draw, so every correlation the simulation models — a
quarterback with his receivers, two backs splitting carries, a defence
against the offence it faces — is carried through for free.

Lineups are then ranked on P(score >= TARGET), where TARGET comes from the
simulation's own distribution of winning scores: for each trial, the best
score any legal lineup could have posted. That is the question a tournament
asks. It is NOT the probability of winning the contest, because the field is
not modelled here; it is the probability of reaching the score a winner
needs, which is the part the simulation can honestly answer.

WHAT IT STILL CANNOT DO
It does not know how many other people built the same lineup. Ownership
enters only as a constraint, never as a score, for the reason recorded in
PROCESS.md: dividing a win rate by a modelled ownership ranked real winning
captains 12th and 20th.

USAGE
  python tools/build_showdown_lineup.py [--trials 2000] [--top 8]
       [--dg 157416] [--own-lo 150] [--own-hi 190] [--cpt-own-max 21]
"""
import argparse
import itertools
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import discover_showdown as ds          # noqa: E402
from captain_ownership import captain_ownership   # noqa: E402
from flex_ownership import flex_ownership         # noqa: E402
from enrich_props import nrm                      # noqa: E402

CAP = ds.CAP
CPT_MULT = ds.CPT_MULT
FLEX_SLOTS = ds.FLEX_SLOTS
CHUNK = 8000          # lineups per block, keeps the score matrix near 60 MB


def log(*a):
    print(*a, flush=True)


def lineup_scores(scores, cpt, combos):
    """Per-trial totals for one captain against every flex combination.

    scores is players x trials. The captain's row is multiplied by 1.5 and
    added to the sum of the five flex rows, trial by trial, so the result is
    the lineup's score in each simulated game rather than an average of
    averages.
    """
    flex_tot = scores[combos].sum(axis=1)          # combos x trials
    return flex_tot + CPT_MULT * scores[cpt]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--trials", type=int, default=2000)
    ap.add_argument("--dg", default="")
    ap.add_argument("--top", type=int, default=8)
    ap.add_argument("--own-lo", type=float, default=150.0)
    ap.add_argument("--own-hi", type=float, default=190.0)
    ap.add_argument("--cpt-own-max", type=float, default=21.0)
    ap.add_argument("--avoid-cpt", default="",
                    help="comma separated names never to captain. Use it when "
                         "a captain's MODELLED ownership is not trusted, not "
                         "to fade chalk on principle: the two most-owned "
                         "captains per slate have returned 1.54x over eight "
                         "slates and 7 of 8 beat their ownership in the top 1%")
    ap.add_argument("--target-q", type=float, default=50.0,
                    help="which quantile of the simulation's winning-score "
                         "distribution to aim at; 50 is its median")
    args = ap.parse_args()

    slates, status = ds.load_slates(args.dg, 1)
    if not slates:
        log("no upcoming showdown to solve")
        return 0 if status == "empty" else 1
    slate = slates[0]

    log(f"regenerating the joint simulation at {args.trials:,} trials")
    import build_projections as bp
    sims, _res = bp.player_scores(args.trials, "dk")
    pool, teams = ds.build_pool(slate, sims, ds.anchor_counts(),
                                ds.kicker_markets(), trials=args.trials,
                                volume=ds.volume_counts(),
                                team_tds=bp.team_touchdowns(_res))
    if not pool or len(pool) < ds.ROSTER:
        log("not enough projectable players")
        return 1

    n = len(pool)
    names = [p["name"] for p in pool]
    scores = np.vstack([p["fp"] for p in pool]).astype(np.float32)
    sal = np.array([p["sal"] for p in pool], dtype=np.int64)
    team = np.array([p["team"] for p in pool])
    log(f"\n{n} players, {scores.shape[1]:,} correlated trials, "
        f"{teams[0]} vs {teams[1]}")

    fl = ds.fantasy_lines()
    own_in = [{"player": p["name"], "sal": p["sal"], "pos": p["pos"],
               "anchors": p.get("anchors"), "fp": fl.get(nrm(p["name"]))}
              for p in pool]
    cpt_own = captain_ownership(own_in)
    flex_own = flex_ownership(own_in)

    combos = np.array(list(itertools.combinations(range(n), FLEX_SLOTS)),
                      dtype=np.int32)
    log(f"{n * len(combos):,} lineups before legality")

    # ---- pass one: what does WINNING look like in each trial ----
    best = np.full(scores.shape[1], -1e9, dtype=np.float32)
    for c in range(n):
        budget = CAP - int(round(sal[c] * CPT_MULT))
        ok = (combos != c).all(axis=1) & (sal[combos].sum(axis=1) <= budget)
        if not ok.any():
            continue
        sub = combos[ok]
        for i in range(0, len(sub), CHUNK):
            tot = lineup_scores(scores, c, sub[i:i + CHUNK])
            np.maximum(best, tot.max(axis=0), out=best)
    target = float(np.percentile(best, args.target_q))
    log(f"\nthe simulation's winning score: median {np.median(best):.1f}, "
        f"25th {np.percentile(best, 25):.1f}, 75th {np.percentile(best, 75):.1f}")
    log(f"ranking every lineup on P(score >= {target:.1f})")

    # ---- pass two: score each legal lineup against that target ----
    avoid = {a.strip().lower() for a in args.avoid_cpt.split(",") if a.strip()}
    if avoid:
        log(f"not captaining: {args.avoid_cpt}")
    rows = []
    for c in range(n):
        if (cpt_own.get(names[c]) or 0) > args.cpt_own_max:
            continue
        if any(a in names[c].lower() for a in avoid):
            continue
        budget = CAP - int(round(sal[c] * CPT_MULT))
        ok = (combos != c).all(axis=1) & (sal[combos].sum(axis=1) <= budget)
        if not ok.any():
            continue
        sub = combos[ok]
        own = (cpt_own.get(names[c]) or 0) + np.array(
            [[flex_own.get(names[j]) or 0 for j in row] for row in sub]).sum(axis=1)
        keep = (own >= args.own_lo) & (own <= args.own_hi)
        both = np.array([len({team[c]} | {team[j] for j in row}) > 1
                         for row in sub])
        keep &= both
        if not keep.any():
            continue
        sub, own = sub[keep], own[keep]
        for i in range(0, len(sub), CHUNK):
            blk = sub[i:i + CHUNK]
            tot = lineup_scores(scores, c, blk)
            p = (tot >= target).mean(axis=1)
            for k in range(len(blk)):
                rows.append((float(p[k]), c, tuple(int(x) for x in blk[k]),
                             float(own[i + k]), float(tot[k].mean())))

    if not rows:
        log("nothing legal inside those constraints; widen --own-lo/--own-hi")
        return 1
    rows.sort(reverse=True)
    log(f"{len(rows):,} lineups meet every constraint\n")

    log("=" * 78)
    log(f"TOP {args.top} BY P(reaching a winning score)")
    log("=" * 78)
    for p, c, combo, own, mean in rows[:args.top]:
        n_a = sum(1 for j in (c,) + combo if team[j] == teams[0])
        log(f"\n   P(win-level) {100 * p:.2f}%   mean {mean:.1f}   "
            f"${int(sal[c] * CPT_MULT + sal[list(combo)].sum()):,}   "
            f"{own:.1f}% owned   {n_a}-{6 - n_a} {teams[0]}")
        log(f"      {'slot':5}{'player':24}{'pos':5}{'tm':4}{'$':>7}{'own':>8}")
        log(f"      {'CPT':5}{names[c][:23]:24}{pool[c]['pos']:5}"
            f"{pool[c]['team']:4}{int(sal[c] * CPT_MULT):>7,}"
            f"{(cpt_own.get(names[c]) or 0):>7.1f}%")
        for j in sorted(combo, key=lambda z: -sal[z]):
            log(f"      {'FLEX':5}{names[j][:23]:24}{pool[j]['pos']:5}"
                f"{pool[j]['team']:4}{sal[j]:>7,}"
                f"{(flex_own.get(names[j]) or 0):>7.1f}%")
    # ---- the point of the exercise, stated as a number ----
    #
    # A lineup's MEAN is exactly the sum of its players' means, by linearity.
    # So ranking by mean IS the old additive rule, and the gap between the two
    # orderings is precisely what correlation buys.
    by_mean = sorted(rows, key=lambda r: -r[4])
    bp_, bc, bcombo, bown, bmean = by_mean[0]
    tp, tc, tcombo, town, tmean = rows[0]
    log("\n" + "=" * 78)
    log("WHAT THE JOINT RULE CHANGES")
    log("=" * 78)
    log(f"   best by JOINT P(>= {target:.1f}):  P {100 * tp:.2f}%   mean {tmean:.1f}")
    log(f"   best by MEAN, the old additive rule: P {100 * bp_:.2f}%   "
        f"mean {bmean:.1f}")
    same = (tc == bc and set(tcombo) == set(bcombo))
    log(f"   same lineup: {'yes' if same else 'NO'}")
    if not same:
        log(f"   the additive pick gives up {100 * (tp - bp_):.2f} points of "
            f"probability to gain {bmean - tmean:.1f} of mean")
        log("   mean rewards six good players; P rewards six that win TOGETHER")
    rank_of_mean_pick = next(i for i, r in enumerate(rows)
                             if r[1] == bc and set(r[2]) == set(bcombo))
    log(f"   the additive pick ranks {rank_of_mean_pick + 1:,} of "
        f"{len(rows):,} under the joint rule")
    return 0


if __name__ == "__main__":
    sys.exit(main())

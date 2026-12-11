#!/usr/bin/env python3
"""
test_kicker_coupling.py — a kicker must be paid by the game he is in.

WHY THIS TEST EXISTS. On 10 December 2026 Minnesota beat New England 10-9.
The entry that won $250,000 captained the New England defence and rostered
the Minnesota defence and Andy Borregales alongside it: 41.00 of its 77.30
points, 53%, from three non-skill players costing $12,800 of the $50,000
cap. All five of the best lineups in hindsight hold the kicker and a defence.

This project's simulation could not see that lineup at ANY scoring
threshold. It ranked it 164,836th of 433,408, and sweeping the target from
124.1 down through 65 never lifted it above 71,587th. The reason was not the
threshold. Kickers were drawn from an independent generator, so the New
England kicker correlated +0.03 with total skill points in the game and went
DOWN 0.52 in the simulation's worst 5% of games. In a 10-9 game the kicker
is the point of the slate, and the model had the sign backwards.

WHAT IS BEING ASSERTED. A kicker's field goals and his own offence's
touchdowns come out of the same drives, so they must move against each
other, and his extra points must move with them. That is close to an
identity. The SIZE of the trade is kicker_model.TD_FG_TRADE and is a
judgement no data in this repository can settle; these tests pin the
direction and the arithmetic, which are not judgements.
"""
import sys

import numpy as np

sys.path.insert(0, "/home/user/Pga_simulator/tools")
import kicker_model as kick

TRIALS = 40000
def mkt(line, over=1.91, under=1.89):
    return {"over": {"line": line, "decimal": over},
            "under": {"line": line, "decimal": under}}


MARKETS = {"FG Made": mkt(1.5), "XP Made": mkt(2.5),
           "Kicking Points": mkt(7.5)}

fails = []


def check(name, ok, detail=""):
    print(f"   {'PASS' if ok else 'FAIL'}  {name}{'  ' + detail if detail else ''}")
    if not ok:
        fails.append(name)


def main():
    rng = np.random.default_rng(11)
    fg, xp, src = kick.expectations(MARKETS)
    print(f"market: {fg:.2f} field goals, {xp:.2f} extra points, from {src}\n")

    # A plausible offence: touchdowns varying trial to trial.
    tds = rng.poisson(2.2, TRIALS).astype(float)

    print("1. the book still sets the mean")
    rates = kick.fg_rates(fg, tds)
    check("per-trial field goal rates average exactly the market's count",
          abs(rates.mean() - fg) < 1e-9, f"{rates.mean():.6f} vs {fg:.6f}")
    check("no rate is negative", rates.min() >= 0.0, f"min {rates.min():.3f}")

    tied = kick.sample_points(rng, MARKETS, TRIALS, tds=tds)
    free = kick.sample_points(rng, MARKETS, TRIALS)
    target = kick.projected_points(MARKETS)[0]
    check("a coupled kicker keeps the documented projection",
          abs(tied.mean() - target) < 0.05,
          f"{tied.mean():.3f} vs {target:.3f}")
    check("an uncoupled kicker keeps it too, unchanged behaviour",
          abs(free.mean() - target) < 0.05,
          f"{free.mean():.3f} vs {target:.3f}")

    print("\n2. the sign, which is the whole point")
    r_tied = float(np.corrcoef(tied, tds)[0, 1])
    r_free = float(np.corrcoef(free, tds)[0, 1])
    check("field goal RATE falls as the offence scores touchdowns",
          float(np.corrcoef(rates, tds)[0, 1]) < -0.9,
          f"{float(np.corrcoef(rates, tds)[0, 1]):+.3f}")
    check("an uncoupled kicker is blind to the game",
          abs(r_free) < 0.02, f"{r_free:+.3f}")
    check("a coupled kicker is NOT blind to it",
          abs(r_tied) > 0.05, f"{r_tied:+.3f}")

    print("\n3. the 10-9 game, the one that cost $250,000")
    # Worst 5% of games for this offence: fewest touchdowns.
    cut = np.percentile(tds, 5)
    grind = tds <= cut
    lift_tied = tied[grind].mean() - tied.mean()
    lift_free = free[grind].mean() - free.mean()
    check("a coupled kicker scores MORE when his offence stalls",
          lift_tied > 0.25, f"{lift_tied:+.2f} points")
    check("an uncoupled kicker does not",
          abs(lift_free) < 0.15, f"{lift_free:+.2f} points")
    check("coupling moves him the right way relative to before",
          lift_tied > lift_free,
          f"{lift_tied:+.2f} against {lift_free:+.2f}")

    print("\n4. turning the judgement off restores the old model exactly")
    flat = kick.fg_rates(fg, tds, trade=0.0)
    check("TD_FG_TRADE of zero gives a constant rate",
          float(flat.std()) < 1e-9, f"sd {float(flat.std()):.2e}")
    check("and that constant is the market's count",
          abs(flat.mean() - fg) < 1e-9)

    print("\n5. degenerate input does not crash or bias")
    same = np.full(TRIALS, 2.0)
    r2 = kick.fg_rates(fg, same)
    check("an offence that always scores the same leaves the rate flat",
          float(r2.std()) < 1e-9 and abs(r2.mean() - fg) < 1e-9)
    zero = np.zeros(TRIALS)
    r3 = kick.fg_rates(fg, zero)
    check("an offence that never scores still gets the market's count",
          abs(r3.mean() - fg) < 1e-9, f"{r3.mean():.6f}")
    out0 = kick.sample_points(rng, MARKETS, TRIALS, tds=zero)
    check("and sampling against it still returns the projection",
          abs(out0.mean() - target) < 0.05,
          f"{out0.mean():.3f} vs {target:.3f}")

    print("\n6. an unpriced kicker is still left out rather than invented")
    check("no markets gives None, coupled",
          kick.sample_points(rng, {}, TRIALS, tds=tds) is None)
    check("no markets gives None, uncoupled",
          kick.sample_points(rng, {}, TRIALS) is None)

    print()
    if fails:
        print(f"{len(fails)} FAILED: {', '.join(fails)}")
        return 1
    print("all checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())

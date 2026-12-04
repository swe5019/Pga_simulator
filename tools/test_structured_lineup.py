#!/usr/bin/env python3
"""The structured builder: it has to return a LEGAL NINE, and it has to be
honest about how hard the nine are to duplicate.

Two things are tested, and the first one is here because it shipped broken.
The greedy fill capped each position but let the ninth and last slot through
without checking anything, so a build that had spent all nine spots on skill
players had no room left for a defence. fills_roster then threw the attempt
away. On a board with plenty of cheap receivers that happened on every single
iteration, and the tool answered "nothing legal at this ownership cap" for
every game, at every cap, which reads like a constraint being too tight rather
than a bug.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import build_structured_lineup as B      # noqa: E402

fails = []


def ok(cond, msg):
    print(f"   {'ok  ' if cond else 'FAIL'} {msg}")
    if not cond:
        fails.append(msg)


print("rarity is -log10 of the product of the ownerships")
ok(abs(B.rarity([{"own": 10.0}] * 2) - 2.0) < 1e-9,
   "two players at 10% score exactly 2.00, a one in a hundred combination")
ok(B.rarity([{"own": 5.0}]) > B.rarity([{"own": 50.0}]),
   "a 5% player is rarer than a 50% one")
chalk = [{"own": o} for o in (41.1, 40.9, 34.4, 34.1, 29.4, 22.9, 21.3, 20.8, 20.5)]
w1129 = [{"own": o} for o in (12.8, 5.9, 4.1, 17.0, 20.8, 18.3, 20.5, 4.8, 5.3)]
ok(abs(B.rarity(w1129) - 8.98) < 0.01,
   f"the 29 Nov winner scores {B.rarity(w1129):.2f}, matching what is "
   f"documented in PROCESS.md")
ok(B.rarity(w1129) - B.rarity(chalk) > 3,
   f"the winner is {B.rarity(w1129) - B.rarity(chalk):.2f} factors of ten "
   f"rarer than the nine most-owned players ({B.rarity(chalk):.2f})")
ok(B.rarity([{"own": 0.0}]) < 1e6,
   "a zero ownership does not divide by zero or return infinity")

print("\nthe cheap slots are where rarity is bought, which is the whole claim")
swap_cheap = list(w1129)
swap_cheap[7] = {"own": 41.1}       # Stevenson 4.8% -> Rodriguez 41.1%
swap_chalk = list(w1129)
swap_chalk[0] = {"own": 19.4}       # Stroud 12.8% -> Lawrence 19.4%
d_cheap = B.rarity(w1129) - B.rarity(swap_cheap)
d_chalk = B.rarity(w1129) - B.rarity(swap_chalk)
ok(d_cheap > 3 * d_chalk,
   f"swapping the 4.8% back costs {d_cheap:.2f} of rarity against {d_chalk:.2f} "
   f"for swapping the quarterback, a {d_cheap / d_chalk:.1f}x difference")

print("\nthe builder returns a roster that can actually be entered")
board, pool = B.load_pool()
print(f"   board: {board['slate']['name']}, {len(pool)} players")
import random      # noqa: E402

games = sorted({p["game"] for p in pool})
rng = random.Random(7)
built = []
for g in games[:4]:
    r = B.build_for_game(pool, g, 165.0, 3, rng, 200, 9.0)
    if r:
        built.append((g, [pool[i] for i in r[1]]))
ok(len(built) > 0,
   f"at least one game produced a build ({len(built)} of {len(games[:4])} tried)")

for g, sel in built:
    tag = f"{g}:"
    ok(len(sel) == 9, f"{tag} nine players")
    ok(B.fills_roster(sel),
       f"{tag} the nine fill QB/RB/RB/WR/WR/WR/TE/FLEX/DST")
    ok(sum(p["pos"] == "DST" for p in sel) == 1,
       f"{tag} exactly one defence, the slot the old fill could skip")
    ok(sum(p["pos"] == "QB" for p in sel) == 1, f"{tag} exactly one quarterback")
    sal = sum(p["sal"] for p in sel)
    ok(sal <= B.CAP, f"{tag} ${sal:,} is within the ${B.CAP:,} cap")
    r = B.rarity(sel)
    ok(r >= 9.0, f"{tag} rarity {r:.2f} respects the floor it was given")
    stacked = max(sum(1 for p in sel if p["game"] == q and p["pos"] != "DST")
                  for q in {x["game"] for x in sel})
    ok(stacked >= 3, f"{tag} {stacked} skill players deep in one game")

print()
if fails:
    print(f"{len(fails)} check(s) FAILED")
    for f in fails:
        print(f"   - {f}")
    sys.exit(1)
print("all checks passed")

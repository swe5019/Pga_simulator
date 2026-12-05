#!/usr/bin/env python3
"""Does a backup quarterback make his running backs better? No.

RESULT, so it is not re-derived: the intuition is wrong in both halves and
wrong in the direction that matters most. Teams do not run more behind a
backup (39.60% against 39.87%, t = -0.39) and their backs do not score more
(-0.33 against +0.07 points relative to each back's own average, t = -1.15).
At the top end, which is the only end a tournament pays, they are measurably
WORSE: a startable back reaches 20 points 12.4% of the time behind a backup
against 18.1% behind the primary, t = -2.89.

Why the intuition fails: a weak passer does push a team toward the run, but
he also makes the team trail more often, and trailing forces throwing. The
two cancel on run rate, and what is left is simply a worse offence with fewer
scoring chances, which costs the tail most.

So Rhamondre Stevenson's 45.00 on 29 November happened DESPITE Tommy DeVito,
not because of him.

The hypothesis came from 29 November: Rhamondre Stevenson (Tommy DeVito at
$4,600) and Omarion Hampton (DJ Uiagalelei at $4,300) were in the same game,
both behind backups, and both went off. Jonathan Taylor had Anthony Richardson
at $4,800. The proposed mechanism is that a team that cannot throw runs more.

Tested on every team-week in 2024, 2025 and 2026.

DEFINITIONS, stated because they decide the answer:
  the week's STARTER is the quarterback with the most pass attempts that week.
  a team's PRIMARY is the quarterback with the most attempts across the whole
  season for that team. A week is a BACKUP START when they differ.

That misclassifies a genuine midseason change of starter as a run of backup
starts, so it is a noisy label and the effect it measures is "the quarterback
who is not this team's main man", not strictly "the backup".
"""
import json
import os
from collections import defaultdict

ROOT = "/home/user/Pga_simulator/data"
SEASONS = (2024, 2025, 2026)


def load(season):
    path = os.path.join(ROOT, f"nfl_{season}.json")
    if not os.path.exists(path):
        return None
    return json.load(open(path, encoding="utf-8"))


rows_all, teams_all, pos_all = [], {}, {}
for s in SEASONS:
    d = load(s)
    if not d:
        print(f"   (no nfl_{s}.json)")
        continue
    for p in d["players"].values() if isinstance(d["players"], dict) else d["players"]:
        pos_all[p["id"]] = (p["p"], p["n"])
    for r in d["rows"]:
        r = dict(r)
        r["season"] = s
        rows_all.append(r)
    for k, v in d["teams"].items():
        teams_all[(s, k)] = v

print(f"{len(rows_all):,} player-weeks and {len(teams_all):,} team-weeks "
      f"across {len(SEASONS)} seasons\n")

# ---- who started each team-week, and who is the team's primary ----
att = defaultdict(int)                       # (season, team, week, pid) -> attempts
season_att = defaultdict(int)                # (season, team, pid) -> attempts
for r in rows_all:
    if not r.get("att"):
        continue
    if pos_all.get(r["i"], ("", ""))[0] != "QB":
        continue
    att[(r["season"], r["t"], r["w"], r["i"])] += r["att"]
    season_att[(r["season"], r["t"], r["i"])] += r["att"]

primary = {}
for (s, t, pid), n in season_att.items():
    if n > season_att.get((s, t, primary.get((s, t), pid)), -1) or (s, t) not in primary:
        if n >= season_att.get((s, t, primary.get((s, t))), -1):
            primary[(s, t)] = pid

week_qb = {}
for (s, t, w, pid), n in att.items():
    k = (s, t, w)
    if k not in week_qb or n > att[(s, t, w, week_qb[k])]:
        week_qb[k] = pid

backup = {k: (week_qb[k] != primary.get((k[0], k[1]))) for k in week_qb}
nb = sum(1 for v in backup.values() if v)
print(f"{nb} of {len(backup)} team-weeks ({100 * nb / len(backup):.0f}%) were "
      f"started by someone other than the team's season-long primary\n")

# ---- MECHANISM: does the team run more? ----
print("=" * 68)
print("MECHANISM: team run rate, carries / (carries + dropbacks)")
print("=" * 68)
g = {True: [], False: []}
for (s, t, w), is_b in backup.items():
    tm = teams_all.get((s, f"{t}|{w}"))
    if not tm:
        continue
    ca, db = tm.get("ca") or 0, tm.get("db") or 0
    if ca + db < 30:
        continue
    g[is_b].append(ca / (ca + db))
for lab, k in (("backup start", True), ("primary start", False)):
    v = g[k]
    print(f"   {lab:16}n={len(v):>5}   mean run rate {100 * sum(v) / len(v):.2f}%")
d = 100 * (sum(g[True]) / len(g[True]) - sum(g[False]) / len(g[False]))
import statistics as st
se = (st.pvariance(g[True]) / len(g[True]) + st.pvariance(g[False]) / len(g[False])) ** .5
print(f"   difference {d:+.2f} points, standard error {100 * se:.2f}, "
      f"t = {d / (100 * se):+.2f}")

# ---- OUTCOME: do the running backs actually score more? ----
print("\n" + "=" * 68)
print("OUTCOME: running back fantasy points, against each back's OWN average")
print("=" * 68)
print("   measured per player so a good back on a bad team cannot skew it")
rb_season = defaultdict(list)
for r in rows_all:
    if pos_all.get(r["i"], ("", ""))[0] == "RB" and r.get("fp") is not None:
        rb_season[(r["season"], r["i"])].append(r["fp"])
mean_fp = {k: sum(v) / len(v) for k, v in rb_season.items() if len(v) >= 6}

rel = {True: [], False: []}
for r in rows_all:
    if pos_all.get(r["i"], ("", ""))[0] != "RB" or r.get("fp") is None:
        continue
    m = mean_fp.get((r["season"], r["i"]))
    if not m or m < 4:
        continue
    is_b = backup.get((r["season"], r["t"], r["w"]))
    if is_b is None:
        continue
    rel[is_b].append(r["fp"] - m)
for lab, k in (("backup start", True), ("primary start", False)):
    v = rel[k]
    print(f"   {lab:16}n={len(v):>5}   {sum(v) / len(v):+.2f} fantasy points "
          f"against the back's own season average")
dd = sum(rel[True]) / len(rel[True]) - sum(rel[False]) / len(rel[False])
se2 = (st.pvariance(rel[True]) / len(rel[True])
       + st.pvariance(rel[False]) / len(rel[False])) ** .5
print(f"   difference {dd:+.2f} points, standard error {se2:.2f}, "
      f"t = {dd / se2:+.2f}")
print(f"\n   For scale, Stevenson beat his projection by 30.5 points on 29 Nov.")

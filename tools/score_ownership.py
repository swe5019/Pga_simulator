#!/usr/bin/env python3
"""
score_ownership.py — RMSE of projected against actual ownership, main slates.

WHY RMSE AND NOT THE MEAN ABSOLUTE ERROR THIS PROJECT USED TO QUOTE.
Both are kept below, but RMSE is the one to watch week to week. Ownership
error is not evenly spread: the twelve players actually owned 30% or more
carry 27.5% of the squared error while the 310 owned under 10% carry 34.9%
of it across three times as many rows. A mean absolute error averages that
away and barely moves when the model blows a call on the chalk, which is
exactly the call that decides a lineup. Squaring keeps it visible. RMSE is
then in the same units as ownership, so 5.9 reads as "typically about six
points off".

TWO SOURCES, AND THE DIFFERENCE MATTERS.
  board   data/boards/board_<date>.json is the model's INPUT as it stood
          before lock, so the row is re-scored through today's ownership()
          and moves when the model changes. This is the row you want.
  archive data/ownership_history/own_<date>_<dg>.json holds OUTPUT
          percentages. They are frozen at whatever model produced them, so
          the row cannot answer "how would today's model do".

That distinction is not pedantry. On 12 December a temperature rise was
fitted on archived percentages and looked worth 0.8 points of error over
five slates. Three of those archives predated the 23 November temperature
change, so the fit was mostly re-deriving a rise that had already shipped.
build_nfl_slate.py now archives the board on every run, so archive-only
rows should disappear from this table over time.

USAGE
  python3 tools/score_ownership.py [--contest mme] [--markdown]
"""
import argparse
import copy
import csv
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
sys.path.insert(0, HERE)

import build_nfl_slate as B          # noqa: E402
from enrich_props import nrm         # noqa: E402

TIERS = [(30, 1e9, "30%+"), (20, 30, "20 to 30%"), (10, 20, "10 to 20%"),
         (5, 10, "5 to 10%"), (0, 5, "under 5%")]


def actual(path):
    out = {}
    with open(path, encoding="utf-8") as fh:
        rdr = csv.DictReader(l for l in fh if not l.startswith("#"))
        for r in rdr:
            if r.get("player") and r.get("all"):
                try:
                    out[nrm(r["player"])] = float(r["all"])
                except ValueError:
                    pass
    return out


def projected(date, contest):
    """(name -> pct, source). Board first; it is the only one that tracks
    the current model."""
    bp = os.path.join(DATA, "boards", f"board_{date}.json")
    if os.path.exists(bp):
        with open(bp, encoding="utf-8") as fh:
            board = json.load(fh)
        players = copy.deepcopy(board["players"])
        B.ownership(players, board.get("scoring", "dk"))
        return ({nrm(p["player"]): (p.get("own") or {}).get(contest)
                 for p in players}, "board")
    hits = sorted(glob.glob(os.path.join(DATA, "ownership_history",
                                         f"own_{date}_*.json")))
    if hits:
        with open(hits[-1], encoding="utf-8") as fh:
            d = json.load(fh)
        return ({nrm(k): v.get(contest) for k, v in d["ownership"].items()},
                "archive")
    return {}, "none"


def stats(pairs):
    n = len(pairs)
    if not n:
        return 0, 0.0, 0.0, 0.0, 0.0
    mse = sum((a - p) ** 2 for a, p in pairs) / n
    mae = sum(abs(a - p) for a, p in pairs) / n
    bias = sum(p - a for a, p in pairs) / n
    return n, mse, mse ** 0.5, mae, bias


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--contest", default="mme",
                    help="se, hs or mme. mme is the default because the "
                         "captures are large-field contests")
    ap.add_argument("--markdown", action="store_true",
                    help="emit the PROCESS.md table")
    args = ap.parse_args()

    dates = sorted(re.search(r"(\d{4}-\d{2}-\d{2})", p).group(1)
                   for p in glob.glob(os.path.join(
                       DATA, "nfl_actual_own_*.csv")))
    if not dates:
        print("no main-slate captures in data/")
        return 1

    rows, allp = [], []
    for date in dates:
        proj, src = projected(date, args.contest)
        if src == "none":
            rows.append((date, "none", 0, 0, 0, 0, 0))
            continue
        act = actual(os.path.join(DATA, f"nfl_actual_own_{date}.csv"))
        pairs = [(a, proj[n]) for n, a in act.items()
                 if proj.get(n) is not None]
        allp += pairs
        rows.append((date, src) + stats(pairs))

    if args.markdown:
        print(f"| Slate | Source | n | **RMSE** | MSE | MAE | Bias |")
        print(f"|---|---|---|---|---|---|---|")
        for d, s, n, mse, rmse, mae, bias in rows:
            if s == "none":
                print(f"| {d} | no projection archived | | | | | |")
                continue
            print(f"| {d} | {s} | {n} | **{rmse:.2f}** | {mse:.1f} "
                  f"| {mae:.2f} | {bias:+.2f} |")
        n, mse, rmse, mae, bias = stats(allp)
        print(f"| **Pooled** | | **{n}** | **{rmse:.2f}** | {mse:.1f} "
              f"| {mae:.2f} | {bias:+.2f} |")
        return 0

    print(f"projected ownership against actual, contest type "
          f"'{args.contest}'\n")
    print(f"{'slate':13}{'source':9}{'n':>5}{'RMSE':>8}{'MSE':>9}"
          f"{'MAE':>7}{'bias':>8}")
    print("-" * 59)
    for d, s, n, mse, rmse, mae, bias in rows:
        if s == "none":
            print(f"{d:13}{'none':9}    no projection archived")
            continue
        print(f"{d:13}{s:9}{n:>5}{rmse:>8.2f}{mse:>9.1f}{mae:>7.2f}"
              f"{bias:>+8.2f}")
    n, mse, rmse, mae, bias = stats(allp)
    print("-" * 59)
    print(f"{'POOLED':13}{'':9}{n:>5}{rmse:>8.2f}{mse:>9.1f}{mae:>7.2f}"
          f"{bias:>+8.2f}")

    mean_a = sum(a for a, _ in allp) / len(allp)
    flat = sum((a - mean_a) ** 2 for a, _ in allp) / len(allp)
    print(f"\npredicting the slate average every time: RMSE {flat ** 0.5:.2f}")
    print(f"the model explains {100 * (1 - mse / flat):.1f}% of the variance")

    print(f"\nwhere the error lives, by ACTUAL ownership")
    print(f"   {'tier':13}{'n':>5}{'RMSE':>8}{'share of squared error':>25}")
    tot = sum((a - p) ** 2 for a, p in allp)
    for lo, hi, lab in TIERS:
        sub = [(a, p) for a, p in allp if lo <= a < hi]
        if not sub:
            continue
        ss = sum((a - p) ** 2 for a, p in sub)
        print(f"   {lab:13}{len(sub):>5}{(ss / len(sub)) ** 0.5:>8.2f}"
              f"{100 * ss / tot:>24.1f}%")

    arch = [d for d, s, *_ in rows if s == "archive"]
    if arch:
        print(f"\n{len(arch)} slate(s) scored from FROZEN archived "
              f"percentages rather than a board: {', '.join(arch)}.")
        print("Those rows cannot answer how today's model would do. Boards "
              "are archived from 12 December on.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

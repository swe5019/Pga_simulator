#!/usr/bin/env python3
"""
build_nfl_slate.py — the DraftKings main slate board. Writes
data/nfl_slate_board.json.

WHAT THIS ADDS OVER THE PROJECTIONS PAGE
A projection says how many points a player scores. A slate board says whether
he is worth rostering, which is a different question, because it depends on his
salary and on how many other people are going to roster him. A 20 point
projection at 8700 and the same 20 at 4700 are not the same play, and a 20 that
everybody is on is not the same as a 20 nobody has.

THE UNIVERSE IS DRAFTKINGS, NOT THE PROJECTIONS
Every player DK lists is shown, including the ones with no projection. 58% of
the slate joined to a projection on the first attempt, and the missing names
were Lamar Jackson, Saquon Barkley, Breece Hall: players whose betting lines
have been pulled, who are correctly absent from the projections and who must
still appear here, because DK is still offering them and a board that hides
them is lying about what the slate contains. They show with a blank projection
and the reason.

OWNERSHIP, AND WHAT IS HONEST ABOUT IT
There is no NFL ownership training data yet, so this is a theory driven model
and is labelled as one. It rests on two things.

  THE CONSTRAINT, which is the part most ownership models get wrong. A lineup
  has exactly one quarterback, so every quarterback's ownership on a slate must
  sum to 100%. Two running backs plus a share of the flex means every running
  back sums to about 230%. That is arithmetic, not opinion, and enforcing it
  stops the usual failure where a model likes eight quarterbacks and quietly
  claims 180% of lineups contain one.

  THE APPEAL, which is opinion and is stated as such. Players are rostered for
  value, for salary salience, and for upside, so appeal is a weighted blend of
  points per thousand, a mild pull toward expensive players who are obviously
  good, and ceiling. A softmax turns appeal into shares, and its temperature
  decides how concentrated the field is.

THE THREE CONTEST COLUMNS ARE ONE MODEL, NOT THREE
Single entry, high stakes and mass multi entry differ by temperature and by how
much ceiling matters, because those fields behave differently: casual single
entry play concentrates on obvious value, sharp high stakes play spreads out
and chases leverage, and mass multi entry spreads furthest because an entrant
is filling two hundred lineups and cannot put the same player in all of them.
Those are documented assumptions about behaviour, not three separately
measured models, and the page says so.

Every build archives its own ownership to data/ownership_history/ so that when
real contest results arrive this becomes checkable rather than permanently
unfalsifiable.
"""
import datetime
import json
import math
import os
import sys
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
HIST = os.path.join(DATA, "ownership_history")

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from enrich_props import nrm  # noqa: E402
from fetch_props import TEAM_ALIAS  # noqa: E402


def dk_team(code):
    """DraftKings' team code in the nflverse spelling the projections use.

    This board is the one file that mixes the two namespaces: `team` arrives
    from the DraftKings pool and `opp` from the projection build, which is
    keyed to nflverse. Only the Rams actually differ, and the cost of not
    translating was larger than it looks:

      - The defence join is `proj_dst[d["tm"]]`, so "LAR" never found the "LA"
        projection and the Rams defence came through with proj None. It was the
        most expensive defence on the 15 November slate at $3,800 and it was
        invisible to the optimiser, the contest simulation and the scenario
        pool, with nothing in any output saying so.
      - A Rams player read team LAR / opp ARI while an Arizona player read team
        ARI / opp LA, so one game produced two scenario names. Its win share
        split in half across ARI/LAR and ARI/LA, and because the field share
        split too and is floored at one lineup in the sample, both halves
        surfaced at the TOP of the leverage table at 14.4x and 6.4x. The two
        most leveraged scenarios on the board were an artifact of a team code.

    Normalising toward nflverse rather than DraftKings because TEAM_ALIAS is
    already the spine every statistic here joins on. The front end does the
    opposite translation for display (TEAM_FIX in nfl.js maps LA to LAR), so
    it is unaffected.
    """
    c = (code or "").upper()
    return TEAM_ALIAS.get(c, c)

# DraftKings NFL classic: QB, RB, RB, WR, WR, WR, TE, FLEX, DST.
# The flex is shared out roughly as it is used in practice, which is mostly
# receivers, then backs, then the occasional tight end.
# The most of a position's ownership any single player may be given. The
# cap is a statement about lineups, not about the player: nobody is in every
# entry. Mass clipped off one player is redistributed across the rest, so
# the position still sums to its roster slots. See ownership().
OWN_CAP = 75.0

# How far a projection may run above the book's own Fantasy Points line
# before the board says so out loud. Generous on purpose: the line is a
# median and a projection is a mean, so a genuinely skewed player sits above
# it, and the point is to catch a blow-up and not to argue with the market.
FP_LINE_SLACK = 1.6

FLEX_SPLIT = {"RB": 0.30, "WR": 0.55, "TE": 0.15}
BASE_SLOTS = {"QB": 1.0, "RB": 2.0, "WR": 3.0, "TE": 1.0, "DST": 1.0}

# How appeal is built. Value dominates, because that is what people actually
# sort by, but not alone: a cheap player with a good value number and no path
# to a usable score is not rostered, and an expensive obvious stud is rostered
# past his value.
W_VALUE = 1.00      # points per thousand of salary
W_SALARY = 0.22     # the pull toward expensive players who are plainly good
W_CEILING = 0.35    # upside, which matters more the larger the field

# How many of a team's players must carry betting markets before an absence of
# one is read as absence of the player. Measured: on a Sunday slate three days
# out every team on the board showed 10 to 14, while on the Tuesday before it
# the whole slate showed almost none and Saquon Barkley and Dallas Goedert
# were among the unpriced. Eight sits in that gap, so the rule is off exactly
# when the book has not turned up yet.
MIN_PRICED_PER_TEAM = 8

# Contest behaviour. Temperature is how concentrated the field is: lower means
# more of the money piles onto the same few players.
# TEMPERATURES WERE RAISED 40% ON 23 NOVEMBER, from 0.78 / 1.00 / 1.25.
#
# The original values were a guess made before any labelled data existed, and
# they ran the softmax too cold. Measured against three contests' actual
# exposures, 270 players over 8, 15 and 22 November, the model was
# OVER-DISPERSED: what it called 40%+ came in at 36.2%, what it called 25 to
# 40% came in at 15.1%, and everything it put below 15% came in HIGHER than
# predicted. Predictions too extreme in both directions is the signature of a
# softmax whose temperature is too low, and the cure is temperature, not a
# post-hoc squeeze, because temperature preserves both the ordering and the
# arithmetic constraint that a position's ownership sums to its roster slots.
#
# Holding each slate out and fitting on the other two returned x1.40 on all
# three folds independently, which is why this is shipped as a measurement
# rather than a tuning. Pooled out-of-sample mean error falls from 3.97 to
# 3.25 and every slate improves: 3.76 to 3.04, 3.38 to 2.95, 4.92 to 3.87.
# Correlation with actual ownership rises from +0.70 to +0.75.
#
# After the change, by what the model SAID (n, modelled, actual):
#     40%+        2   67.6%  59.5%      was 5 at 60.0% against 36.2%
#     25 to 40    4   28.6%  22.0%      was 9 at 30.5% against 15.1%
#     15 to 25   12   18.2%  14.6%
#     8 to 15    45   10.4%  12.7%
#     3 to 8    133    4.9%   6.2%
#     under 3    74    1.8%   1.7%
#
# The relative spacing between the three contest types is unchanged, because
# nothing has been measured about how they differ from each other: only their
# common scale was wrong. Refit the multiplier as more contests land.
#
# A FURTHER x1.60 WAS FITTED ON 12 DECEMBER AND REVERTED THE SAME DAY. The
# measurement was confounded and the reasoning is kept here so it is not
# repeated.
#
# Five main slates have both a pre-lock projection in data/ownership_history
# and a transcribed capture. Pooling all five, the regression of actual
# ownership on projected has slope 0.519 and leave-one-slate-out picks
# 1.51, 1.62, 1.62, 1.66, 1.62, which looks exactly like the independent
# agreement the x1.40 shipped on, pooled error 4.605 to 3.804.
#
# IT IS AN ARTEFACT OF WHEN THE ARCHIVES WERE WRITTEN. The 8, 15 and 22
# November files were built BEFORE the x1.40 went in, so they hold the old
# cold softmax: Emmett Johnson at 75.0%, Joe Milton at 74.2%. They are 270
# of the 409 matched players, so a fit pooled over all five mostly
# re-derives a rise that has already shipped. Split by era:
#
#     pre-change  (08, 15, 22 Nov)   best multiplier 1.66
#     post-change (29 Nov, 06 Dec)   best multiplier 1.18
#
# and the two post-change slates disagree with each other, 1.18 and 1.48.
# Applying the pooled 1.60 to them is worth only 4.632 to 4.466, not the
# 0.801 the pooled figure advertised, and test_ownership_calibration, which
# REBUILDS the model from archived boards rather than transforming archived
# percentages, gets worse under it: 3.25 to 3.65.
#
# So the shipped temperature may still be slightly cold, somewhere around
# x1.2, but two slates that disagree is not a measurement. What is needed is
# boards archived for 29 November and 6 December, which do not exist:
# data/boards stops at 22 November, which is why the calibration test can
# only ever see the pre-change era. Fix the archiving, collect three
# post-change slates, then refit.
#
# One thing IS settled, and it is a trap worth naming. Binning the error by
# ACTUAL ownership says the model under-calls chalk; binning by PROJECTED
# ownership says it over-calls. Conditioning on the outcome makes any noisy
# predictor look low at the top purely through regression to the mean, so
# only the projected direction answers "when the model says 40%, what
# happens". The same objection applies to the showdown captain finding.
CONTESTS = {
    # Casual, one lineup, picks the obvious plays.
    "se": {"temp": 1.09, "ceil": 0.20,
           "label": "Single entry: concentrated on obvious value"},
    # Sharp money, aware of what the field is doing, actively avoids it.
    "hs": {"temp": 1.40, "ceil": 0.45,
           "label": "High stakes: flatter, pays for upside"},
    # Two hundred lineups each, so the same player cannot be in all of them.
    "mme": {"temp": 1.75, "ceil": 0.60,
            "label": "Mass multi entry: flattest, chases ceiling"},
}

# A score a position needs on this slate to belong in a winning lineup, taken
# from the slate itself rather than fixed: the Nth best projected player at
# that position, where N is roughly how many make a good lineup.
BOOM_RANK = {"QB": 3, "RB": 6, "WR": 9, "TE": 3}


# A player needs this much expected involvement to count toward the price
# curve. The point is to exclude people who are not really playing: a deep
# backup priced at 3000 who will not touch the ball scores zero, and letting
# those into the fit drags the curve at cheap prices down toward nothing, which
# then makes every cheap player who DOES play look like enormous value. That is
# the single thing that makes a naive value column useless.
# Per position, because "a real role" means completely different volumes at
# each. A starting quarterback throws thirty times and his backup throws none,
# so one shared threshold either lets every backup quarterback into the fit or
# throws out half the receivers. A single figure of two touches left the
# quarterback curve expecting 1.6 points at four thousand dollars, which made
# every cheap starter look like a miracle.
MIN_ROLE = {"QB": 15.0, "RB": 5.0, "WR": 3.0, "TE": 2.0}
MIN_ROLE_DEFAULT = 3.0
# How wide a window the rolling median uses, as a share of the position's
# players. Wide enough to be steady, narrow enough to follow the curve.
FIT_WINDOW = 0.30


def log(*a):
    print(*a, flush=True)


def price_curve(group):
    """Expected DK score at each salary for one position.

    WHY A CURVE AND NOT POINTS PER DOLLAR. Points per thousand is the usual
    value column and it is mechanically biased: salary does not buy points at
    a constant rate, so the cheapest players always look like the best value
    and the column mostly ranks by price. Comparing a player against what his
    OWN price typically returns removes that, and the number means something
    plain: zero is a player scoring like a typical starter at his price, and
    positive is beating his price tag.

    Fitted with a rolling median and then forced upward-only, because a steady
    middle beats a least squares line that one 40 point ceiling can tilt, and
    because expected score cannot genuinely fall as salary rises. With no
    usable sample the position gets no curve at all rather than a guessed one.
    """
    pts = sorted(((p["sal"], p["proj"]) for p in group), key=lambda x: x[0])
    n = len(pts)
    if n < 8:
        return None
    w = max(3, int(n * FIT_WINDOW))
    xs = [x for x, _ in pts]
    fitted = []
    for i in range(n):
        lo = max(0, i - w // 2)
        hi = min(n, lo + w)
        lo = max(0, hi - w)
        win = sorted(y for _, y in pts[lo:hi])
        fitted.append(win[len(win) // 2])
    # Monotone: paying more cannot be expected to return less.
    for i in range(1, n):
        if fitted[i] < fitted[i - 1]:
            fitted[i] = fitted[i - 1]
    return xs, fitted


def curve_value(curve, sal):
    """Expected score at this salary, interpolated along the fitted curve."""
    if not curve:
        return None
    xs, ys = curve
    if sal <= xs[0]:
        return ys[0]
    if sal >= xs[-1]:
        return ys[-1]
    for i in range(1, len(xs)):
        if sal <= xs[i]:
            x0, x1 = xs[i - 1], xs[i]
            y0, y1 = ys[i - 1], ys[i]
            if x1 == x0:
                return y1
            t = (sal - x0) / (x1 - x0)
            return y0 + t * (y1 - y0)
    return ys[-1]


# An entry count this large is DraftKings' way of saying "no cap", not a real
# field, so it is ignored when measuring how busy a draft group is.
UNCAPPED_ENTRIES = 1_000_000


def contest_volume():
    """Entries per draft group, from the archived list of open contests.

    This is the only honest measure of which slate people actually play.
    """
    path = os.path.join(DATA, "nfl_contests.json")
    if not os.path.exists(path):
        return {}
    try:
        with open(path, encoding="utf-8") as f:
            doc = json.load(f)
    except ValueError:
        return {}
    vol = {}
    for c in (doc.get("contests") or {}).values():
        dg = c.get("dg")
        e = c.get("entries") or 0
        if dg and e < UNCAPPED_ENTRIES:
            vol[int(dg)] = vol.get(int(dg), 0) + e
    return vol


def pick_slate(doc):
    """The main slate: the classic one people are actually entering.

    This used to mean "the most teams", which is wrong in a way that was
    invisible from inside the data. DraftKings posts a board on Thursday that
    spans the whole week, all fifteen games and thirty teams, and it beat the
    Sunday main slate on team count every single time. Nobody plays it: it had
    ZERO open contests against 1.5 million entries and every major tournament,
    the Millionaire included, sitting on the Sunday group. So the board, the
    projections, the ownership, the contest simulation and the scenarios were
    all being built for a slate with nothing running on it.

    Entry volume is the measure that matters, and the contest archive carries
    it. Team count stays as the fallback for when the archive has nothing to
    say, which is how this behaved before.
    """
    now = datetime.datetime.now(datetime.timezone.utc)
    classics = [s for s in doc["slates"] if s.get("kind") == "classic"]
    vol = contest_volume()
    future = []
    for s in classics:
        try:
            st = datetime.datetime.fromisoformat(s["start"].replace("Z", "+00:00"))
        except (ValueError, KeyError):
            continue
        if st > now:
            future.append((vol.get(int(s.get("dg") or 0), 0), s["teams"], st, s))
    if future:
        busiest = max(f[0] for f in future)
        if busiest > 0:
            future.sort(key=lambda x: (-x[0], x[2]))
            chosen = future[0]
            log(f"   slate picked on contest volume: dg={chosen[3].get('dg')} "
                f"{chosen[3].get('name')!r} with {chosen[0]:,} entries across "
                f"its open contests")
            for f in sorted(future, key=lambda x: -x[0])[1:4]:
                log(f"      runner up dg={f[3].get('dg')} {f[3].get('name')!r} "
                    f"{f[0]:,} entries")
            return chosen[3]
        log("   no contest volume recorded for any open slate; "
            "falling back to the largest by team count")
        future.sort(key=lambda x: (-x[1], x[2]))
        return future[0][3]

    # NOTHING UPCOMING. This used to fall through to the largest classic slate
    # by team count whatever its date, which silently built a board, a field
    # and a full set of scenarios for a game that had already been played. It
    # happened on 24 November: the archive in the running job's checkout was
    # two days stale, held no future slate, and the tool solved "Sun Nov 22
    # Main, 3 games" without a word of complaint. A board for a finished slate
    # is worse than no board, because nothing downstream can tell the
    # difference.
    if classics:
        newest = max(classics, key=lambda s: s.get("start") or "")
        log("   NO UPCOMING CLASSIC SLATE in data/nfl_dk.json. The newest it "
            f"holds is {newest.get('name')!r}, which started "
            f"{newest.get('start')}. Refusing to build a board for a slate "
            f"that has already played; refresh the DraftKings archive "
            f"(fetch-nfl.yml) and run this again.")
    else:
        log("   no classic slates at all in data/nfl_dk.json")
    return None


def curve_at(curve, x):
    """P(score >= x), read off the stored threshold curve with straight line
    interpolation between the points it carries."""
    if not curve:
        return None
    pts = sorted((float(k), v) for k, v in curve.items())
    if x <= pts[0][0]:
        return pts[0][1]
    if x >= pts[-1][0]:
        # Beyond the last threshold, decay rather than clamp, so a player who
        # can reach 40 is not treated the same as one who cannot.
        last_x, last_p = pts[-1]
        prev_x, prev_p = pts[-2]
        if last_p <= 0 or prev_p <= 0:
            return last_p
        rate = (math.log(prev_p) - math.log(last_p)) / (last_x - prev_x)
        return max(last_p * math.exp(-rate * (x - last_x)), 0.0)
    for (x0, p0), (x1, p1) in zip(pts, pts[1:]):
        if x0 <= x <= x1:
            if x1 == x0:
                return p0
            t = (x - x0) / (x1 - x0)
            return p0 + t * (p1 - p0)
    return pts[-1][1]


def ownership(players, scoring):
    """Projected ownership for each contest type, position by position.

    Normalised so that the total at each position equals the number of roster
    slots it fills. That constraint is arithmetic: one quarterback per lineup
    means every quarterback on the slate shares 100% between them."""
    slots = dict(BASE_SLOTS)
    for pos, share in FLEX_SPLIT.items():
        slots[pos] = slots.get(pos, 0.0) + share

    by_pos = defaultdict(list)
    for p in players:
        if p.get("proj") is None or not p.get("sal"):
            continue
        by_pos[p["pos"]].append(p)

    for pos, group in by_pos.items():
        total = slots.get(pos, 1.0) * 100.0
        vals = [(p["proj"] / (p["sal"] / 1000.0)) for p in group]
        ceils = [p.get("ceil") or p["proj"] for p in group]
        sals = [p["sal"] for p in group]
        if not vals:
            continue
        # Standardised inside the position, since a value of 3.0 means
        # something different at quarterback than at tight end.
        def z(xs):
            m = sum(xs) / len(xs)
            sd = (sum((x - m) ** 2 for x in xs) / len(xs)) ** 0.5
            return [((x - m) / sd) if sd > 1e-9 else 0.0 for x in xs]

        zv, zc, zs = z(vals), z(ceils), z(sals)
        for key, cfg in CONTESTS.items():
            appeal = [W_VALUE * zv[i] + W_SALARY * zs[i]
                      + (W_CEILING + cfg["ceil"]) * zc[i]
                      for i in range(len(group))]
            t = max(cfg["temp"], 1e-6)
            mx = max(appeal)
            ex = [math.exp((a - mx) / t) for a in appeal]
            s = sum(ex) or 1.0
            shares = [total * e / s for e in ex]

            # Nobody is in every lineup, so one player is capped at OWN_CAP.
            # THE MASS HE LOSES GOES BACK TO THE OTHERS rather than
            # disappearing, because this normalisation is an identity and not
            # a preference: two running back slots plus the flex share mean
            # every running back on the slate shares 230% between them.
            #
            # Clipping without redistributing silently broke that. On
            # 13 December Sione Vaki was projected 35.63 against a book
            # fantasy line of 16.65, the softmax gave him about 148% of the
            # position, the cap clipped him to 75, and the other 73 points
            # evaporated: RB ownership summed to 156.5% instead of 230% and
            # EVERY other back on the board read about a third too low. One
            # bad projection is one bad player, and it must not be allowed to
            # deflate the whole position.
            #
            # Looped because handing the spill back can push the next player
            # over the cap in turn. It converges in a couple of passes; the
            # bound is there so a degenerate slate cannot spin.
            for _ in range(16):
                over = [i for i, v in enumerate(shares) if v > OWN_CAP + 1e-9]
                if not over:
                    break
                spill = sum(shares[i] - OWN_CAP for i in over)
                for i in over:
                    shares[i] = OWN_CAP
                rest = [i for i in range(len(shares))
                        if shares[i] < OWN_CAP - 1e-9]
                base = sum(shares[i] for i in rest)
                if not rest or base <= 1e-9:
                    break           # everyone is at the cap; nothing to do
                for i in rest:
                    shares[i] += spill * shares[i] / base

            for i, p in enumerate(group):
                p.setdefault("own", {})[key] = round(shares[i], 1)


def main():
    dk_path = os.path.join(DATA, "nfl_dk.json")
    pr_path = os.path.join(DATA, "nfl_projections.json")
    if not os.path.exists(dk_path):
        log("no nfl_dk.json; run fetch_nfl.py first")
        return 1
    if not os.path.exists(pr_path):
        log("no nfl_projections.json; run build_projections.py first")
        return 1
    with open(dk_path, encoding="utf-8") as f:
        dk = json.load(f)
    with open(pr_path, encoding="utf-8") as f:
        pr = json.load(f)

    slate = pick_slate(dk)
    if slate is None:
        log("no classic slate on offer")
        return 1
    log(f"slate: {slate['name']}  ({slate['teams']} teams, "
        f"{len(slate['players'])} players, draft group {slate['dg']})")

    proj = {nrm(p["player"]): p for p in pr["players"]}
    # DraftKings calls a defense by its nickname ("Rams") and the projections
    # call it by team ("LA DST"), so those two never match on name. Defenses
    # join on the team code instead, which is the only thing both agree on.
    proj_dst = {p["team"]: p for p in pr["players"] if p["pos"] == "DST"}
    scoring = "dk"

    # ONCE THE BOOK HAS PRICED A TEAM, NO MARKET MEANS NOT PLAYING.
    #
    # Same hole the showdown pool had, and the same player found it: somebody
    # placed on injured reserve after playing in the latest completed week
    # drops OFF the practice report rather than onto it, so the ruled-out rule
    # has nothing to read, and the "gone quiet for two weeks" rule has not
    # reached him. He keeps a role prior projection, and a projection divided
    # by a cheap salary is what an optimiser chases.
    #
    # GATED PER TEAM, NOT PER SLATE, because books post game by game. On a
    # Tuesday almost nobody is priced and this must do nothing at all: on
    # 2 December the median priced player carried six lines and Saquon Barkley
    # and Dallas Goedert carried none, so a slate-wide rule would have deleted
    # them. By midweek the same two are priced and every team on the slate
    # carries 10 to 14 players with markets, which is when the rule should
    # start biting. A team's own coverage is what separates those two states.
    #
    # The player is NOT removed from the board, because the board deliberately
    # lists every player DraftKings prices. He loses his projection, which is
    # what makes him unownable and unoptimisable, and gains the explanation
    # already used for everyone else without one.
    priced_by_team = defaultdict(int)
    for pp in pr["players"]:
        if pp["pos"] != "DST" and (pp.get("anchors") or []):
            priced_by_team[pp["team"]] += 1

    players, matched, unmatched, gated = [], 0, defaultdict(int), []
    for d in slate["players"]:
        key = nrm(d["n"])
        tm = dk_team(d["tm"])
        pp = proj_dst.get(tm) if d["pos"] == "DST" else proj.get(key)
        row = {"player": d["n"], "pos": d["pos"], "team": tm,
               "sal": d["sal"]}
        if pp:
            sc = pp.get(scoring) or {}
            st = pp.get("stats") or {}
            row.update({
                "opp": pp.get("opp"),
                # Expected involvement, used to decide who is really playing
                # and therefore belongs in the price curve.
                "touches": round((st.get("tgt") or 0) + (st.get("car") or 0)
                                 + (st.get("patt") or 0), 2),
                "proj": sc.get("mean"), "med": sc.get("med"),
                "floor": sc.get("p25"), "ceil": sc.get("ceil"),
                "super": sc.get("super"),
                "curve": sc.get("curve"),
                "thin": pp.get("thin"), "anchors": len(pp.get("anchors") or []),
                # No betting market on this player at all, so his projection is
                # a role prior and nothing else. The number is not merely
                # uncertain, it is biased LOW, because the prior is
                # conservative and the ownership model then reads the poor
                # value and buries him.
                #
                # On 15 November Justin Jefferson came through with zero
                # anchors at $6,800. The prior gave him 12.55 points, the
                # ownership model called him 3.1%, and the field owned him
                # 40.0%. A 36.9 point miss, the largest this model has made,
                # and it read as a leverage play to anyone who trusted it.
                # Flagged so nothing downstream can mistake an absent market
                # for an unpopular player.
                "noMarket": not (pp.get("anchors") or []),
            })
            if (d["pos"] != "DST" and row["noMarket"]
                    and priced_by_team.get(tm, 0) >= MIN_PRICED_PER_TEAM):
                gated.append(row)
                for k in ("proj", "med", "floor", "ceil", "super", "curve"):
                    row[k] = None
                row["why"] = (
                    f"No projection. The book has priced {priced_by_team[tm]} "
                    f"{tm} players for this week and posts nothing on him, "
                    f"which is what a player on injured reserve or inactive "
                    f"looks like. DraftKings still lists him, so he is shown "
                    f"rather than hidden.")
            for k in ("outAhead", "outBasis", "roleCtx", "roleCtxN",
                      "selfOut", "selfBasis", "selfInjury", "roleUnknown"):
                if k in pp:
                    row[k] = pp[k]
            matched += 1
        else:
            row["why"] = ("No projection. Either he has not played in weeks and "
                          "carries no betting lines, which is what a player on "
                          "injured reserve looks like, or he is hurt and the "
                          "market has pulled his lines, or he is not on a current "
                          "roster. DraftKings still lists him, so he is shown "
                          "rather than hidden.")
            unmatched[d["pos"]] += 1
        players.append(row)

    if gated:
        gated.sort(key=lambda r: -r["sal"])
        log(f"\n{len(gated)} player(s) had a projection REMOVED: their team is "
            f"priced for this week and the book posts nothing on them:")
        for r in gated[:12]:
            log(f"      {r['pos']:4}{r['player'][:22]:24}${r['sal']:<7}{r['team']}")

    log(f"{matched} of {len(players)} DK players carry a projection")
    if unmatched:
        log("   without one: " + ", ".join(f"{v} {k}" for k, v in
                                           sorted(unmatched.items(),
                                                  key=lambda kv: -kv[1])))

    # Super ceiling, and how often a player reaches what his position needs on
    # THIS slate rather than some fixed number.
    by_pos = defaultdict(list)
    for p in players:
        if p.get("proj") is not None:
            by_pos[p["pos"]].append(p)
    thresholds = {}
    for pos, group in by_pos.items():
        n = BOOM_RANK.get(pos)
        if not n or len(group) < n:
            continue
        ranked = sorted(group, key=lambda p: -(p.get("ceil") or 0))
        thresholds[pos] = round(ranked[n - 1].get("ceil") or 0, 1)
    log("   score each position needs on this slate: "
        + ", ".join(f"{k} {v}" for k, v in sorted(thresholds.items())))

    for p in players:
        c = p.get("curve")
        if not c:
            continue
        t = thresholds.get(p["pos"])
        if t:
            p["boom"] = round(curve_at(c, t) * 100, 1)


    ownership(players, scoring)

    # VALUE, against the price curve rather than as points per dollar.
    curves, fitn = {}, {}
    for pos, group in by_pos.items():
        floor = MIN_ROLE.get(pos, MIN_ROLE_DEFAULT)
        real = [p for p in group if (p.get("touches") or 0) >= floor]
        c = price_curve(real)
        if c:
            curves[pos] = c
            fitn[pos] = len(real)
    log("\nprice curve, expected DK score at a salary, fitted per position")
    log("   (only players with a real role count, so cheap prices are not "
        "dragged down by people who will not play)")
    for pos in sorted(curves):
        xs, ys = curves[pos]
        log("   %-3s %3d with a real role (%.0f+ touches)   "
            "%5d -> %4.1f pts   %5d -> %4.1f pts"
            % (pos, fitn[pos], MIN_ROLE.get(pos, MIN_ROLE_DEFAULT),
               xs[0], ys[0], xs[-1], ys[-1]))
    for pos, group in by_pos.items():
        if pos not in curves:
            continue
        for p in group:
            exp = curve_value(curves[pos], p["sal"])
            if exp is None:
                continue
            p["expected"] = round(exp, 1)
            p["value"] = round(p["proj"] - exp, 1)
            p["ppk"] = round(p["proj"] / (p["sal"] / 1000.0), 2)

    for p in players:
        if p.get("proj") is None or not p.get("sal"):
            continue
        own = p.get("own") or {}
        # Leverage: how often he delivers what the slate needs, against how
        # much of the field is on him. Positive means the field is
        # under-rostering the outcome he actually produces.
        if p.get("boom") is not None and own.get("mme") is not None:
            p["gpp"] = round(p["boom"] - own["mme"], 1)

    players.sort(key=lambda p: -(p.get("proj") or -1))
    built = datetime.datetime.now(datetime.timezone.utc).strftime(
        "%Y-%m-%dT%H:%M:%SZ")
    payload = {
        "built": built,
        "slate": {"name": slate["name"], "dg": slate["dg"],
                  "start": slate["start"], "teams": slate["teams"],
                  "games": slate["teams"] // 2},
        "scoring": scoring,
        "count": len(players),
        "projected": matched,
        "thresholds": thresholds,
        "priceCurve": {pos: {"sal": xs, "exp": [round(y, 2) for y in ys]}
                       for pos, (xs, ys) in curves.items()},
        "contests": {k: v["label"] for k, v in CONTESTS.items()},
        "ownershipCalibrated": False,
        "players": players,
    }
    # Said out loud every run. A priced-up player with no market behind him is
    # the one failure this board cannot detect on its own: the projection looks
    # ordinary, the ownership looks low, and the two together look like a
    # leverage play. Jefferson at $6,800 with zero anchors read as 3.1% owned
    # and came in at 40.0%.
    blind = sorted((p for p in players
                    if p.get("noMarket") and p.get("proj") is not None
                    and p.get("sal", 0) >= 5000),
                   key=lambda p: -p["sal"])
    if blind:
        log(f"\n   WARNING: {len(blind)} player(s) priced $5,000 or more carry "
            f"NO betting market, so their projection is a role prior and their "
            f"ownership is a guess biased low. Do not read them as contrarian:")
        for p in blind:
            own = (p.get("own") or {}).get("mme")
            log(f"      {p['pos']:4}{p['player'][:22]:24}${p['sal']:<6} "
                f"proj {p['proj']:>5.1f}  own {own if own is None else f'{own:.1f}%':>6}"
                f"{'  (also thin on games)' if p.get('thin') else ''}")

    # THE BOOK PRICES FANTASY POINTS DIRECTLY. Compare against it.
    #
    # Anchoring fits each prop's PROBABILITY and never looks at the mean, so
    # a distribution can hit every target and still have a runaway mean if it
    # is skewed enough. On 13 December Sione Vaki matched all six of his
    # anchors to within a point of the book's own fair odds while simulating
    # 32.4 rush attempts against a 15.5 line and 11.4 targets against 3.5.
    # His projection came out 35.63 against the book's fantasy line of 16.65.
    # Nothing caught it: he was not thin, he had six anchors and 14.8
    # effective games, and the board shipped with him at the ownership cap.
    #
    # This is only a warning. The fantasy line is the single best external
    # check available and disagreeing with it is not automatically wrong, so
    # it is not allowed to silently rewrite a projection.
    try:
        import discover_showdown as _ds
        fl = _ds.fantasy_lines()
    except Exception:                                      # noqa: BLE001
        fl = {}
    off = []
    for p in players:
        if p.get("proj") is None or not p.get("sal"):
            continue
        line = fl.get(nrm(p["player"]))
        if not line or line < 4.0:
            continue
        if p["proj"] >= max(FP_LINE_SLACK * line, line + 6.0):
            off.append((p["proj"] / line, p, line))
    if off:
        off.sort(key=lambda t: -t[0])
        log(f"\n   WARNING: {len(off)} projection(s) exceed the book's own "
            f"Fantasy Points line by more than {FP_LINE_SLACK:g}x. The book "
            f"prices this quantity directly, so treat these as suspect and "
            f"check the anchors before trusting the ownership beside them:")
        for ratio, p, line in off:
            own = (p.get("own") or {}).get("mme")
            log(f"      {p['pos']:4}{p['player'][:22]:24}${p['sal']:<6} "
                f"proj {p['proj']:>5.1f} vs book {line:>5.1f}  ({ratio:.2f}x)"
                f"  own {own if own is None else f'{own:.1f}%':>6}")

    out = os.path.join(DATA, "nfl_slate_board.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(payload, f, separators=(",", ":"))
    log(f"\nwrote nfl_slate_board.json ({os.path.getsize(out) // 1024} KB)")

    # Archived so that the ownership model stops being unfalsifiable the
    # moment real contest results exist to compare it against.
    os.makedirs(HIST, exist_ok=True)
    snap = {
        "built": built, "dg": slate["dg"], "slate": slate["name"],
        "ownership": {p["player"]: p["own"] for p in players if p.get("own")},
        # Salary and projection archived alongside, so that once actual
        # results exist the price curve can be refitted on what players really
        # scored at each price rather than on what this model expected them to.
        "priced": {p["player"]: [p["sal"], p.get("proj")]
                   for p in players if p.get("sal")},
    }
    sp = os.path.join(HIST, f"own_{built[:10]}_{slate['dg']}.json")
    with open(sp, "w", encoding="utf-8") as f:
        json.dump(snap, f, separators=(",", ":"))
    log(f"archived projected ownership to {os.path.relpath(sp, ROOT)}")

    # AND THE BOARD ITSELF, which is the input the ownership model actually
    # consumes. Archiving the OUTPUT percentages is not enough to test a
    # change to the model, because a percentage already has the old
    # temperature baked into it. test_ownership_calibration rebuilds the
    # model from a board and so measures the model as it stands today.
    #
    # Only three boards existed before 12 December, all written by hand for
    # 8, 15 and 22 November, and all from BEFORE the temperature was raised
    # x1.40 on 23 November. That froze the calibration test on an era the
    # model has already left, and it is why a x1.60 rise fitted on the
    # archived percentages looked like a 0.8 point win on five slates when
    # it was mostly re-deriving the x1.40: see the note above CONTESTS.
    bdir = os.path.join(DATA, "boards")
    os.makedirs(bdir, exist_ok=True)
    bp = os.path.join(bdir, f"board_{built[:10]}.json")
    with open(bp, "w", encoding="utf-8") as f:
        json.dump(payload, f, separators=(",", ":"))
    log(f"archived the board to {os.path.relpath(bp, ROOT)}")

    # Does the constraint hold. If quarterback ownership does not sum to 100
    # the normalisation is broken and every number on the page is wrong.
    log("\nownership sums, which are arithmetic rather than opinion:")
    for pos in ("QB", "RB", "WR", "TE"):
        want = (BASE_SLOTS.get(pos, 0) + FLEX_SPLIT.get(pos, 0)) * 100
        for key in CONTESTS:
            got = sum(p["own"][key] for p in players
                      if p.get("own") and p["pos"] == pos)
            flag = "" if abs(got - want) < max(2.0, want * 0.03) else "   <-- OFF"
            log(f"   {pos:<3} {key:<4} {got:7.1f}% against {want:6.1f}%{flag}")

    log("\ntop 12 by leverage, which is boom rate minus mass multi entry ownership:")
    log("%-24s %-4s %6s %6s %6s %6s %7s %7s %7s"
        % ("player", "pos", "$", "proj", "exp", "value", "boom%", "own%", "gpp"))
    rank = [p for p in players if p.get("gpp") is not None]
    for p in sorted(rank, key=lambda p: -p["gpp"])[:12]:
        log("%-24s %-4s %6d %6.1f %6.1f %+6.1f %7.1f %7.1f %+7.1f"
            % (p["player"][:24], p["pos"], p["sal"], p["proj"],
               p.get("expected") or 0, p.get("value") or 0,
               p["boom"], p["own"]["mme"], p["gpp"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())

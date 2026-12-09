"""
test_population_check.py — does the population check actually catch anything.

A check that passes on good data proves nothing. Every arithmetic check in
this pipeline was passing, continuously, while four separate population bugs
were live, and each one was found by a person reading the page.

So this injects the exact shape of each bug into a copy of the projections and
asserts that the check fails on it:

  a heavily priced player silently dropped        the McCaffrey shape
  a projected player from an old roster           the Philip Rivers shape
  a projected player who is on injured reserve    the Jayden Reed shape
  a team left without a quarterback
  forty percent of the board vanishing overnight

It restores the real file afterwards whatever happens. If this ever stops
catching all five, the check has been weakened and the thing it guards is
unguarded again.
"""
import json, os, shutil, subprocess, sys
D='/home/user/Pga_simulator/data'
PR=f'{D}/nfl_projections.json'; BL=f'{D}/population_baseline.json'
BK = os.environ.get('POPTEST_TMP') or '/tmp'
shutil.copy(PR, f'{BK}/pr.bak')
if os.path.exists(BL): shutil.copy(BL, f'{BK}/bl.bak')

def run():
    r=subprocess.run([sys.executable,'/home/user/Pga_simulator/tools/verify_population.py'],
                     capture_output=True, text=True, cwd='/home/user/Pga_simulator')
    fails=[l for l in r.stdout.splitlines() if l.startswith('FAIL')]
    return r.returncode, fails

def restore():
    shutil.copy(f'{BK}/pr.bak', PR)
    if os.path.exists(f'{BK}/bl.bak'): shutil.copy(f'{BK}/bl.bak', BL)

def mutate(fn, label, expect):
    restore()
    d=json.load(open(PR)); fn(d); json.dump(d, open(PR,'w'), separators=(',',':'))
    code, fails = run()
    hit = any(expect.lower() in f.lower() for f in fails)
    print(f'{"CAUGHT " if (code!=0 and hit) else "MISSED "} {label}')
    for f in fails[:1]: print(f'           {f[:150]}')
    return code!=0 and hit

base=json.load(open(PR))
ok=[]

# 1. The McCaffrey shape: a heavily priced player silently dropped.
def drop_priced(d):
    import sys; sys.path.insert(0,'/home/user/Pga_simulator/tools')
    from enrich_props import nrm
    pf={}
    for p in json.load(open(f'{D}/nfl_props_full.json'))['props']:
        if p.get('pos') in ('QB','RB','WR','TE'):
            pf[p.get('skey') or nrm(p['player'])]=pf.get(p.get('skey') or nrm(p['player']),0)+1
    heavy={k for k,v in pf.items() if v>=6}
    d['players']=[p for p in d['players'] if nrm(p['player']) not in heavy or p['pos']=='DST']
    d['count']=len(d['players'])
ok.append(mutate(drop_priced,'McCaffrey shape: heavily priced players dropped','not projected'))

# 2. The Philip Rivers shape: a ghost from an old roster.
def add_ghost(d):
    g=dict(d['players'][0]); g.update({'player':'Philip Rivers','pos':'QB','team':'IND','anchors':[]})
    d['players'].append(g); d['count']=len(d['players'])
ok.append(mutate(add_ghost,'Philip Rivers shape: a ghost from an old roster','no current roster'))

# 3. The Jayden Reed shape: on IR, no lines, still projected.
def add_stale(d):
    g=dict(d['players'][0]); g.update({'player':'Jayden Reed','pos':'WR','team':'GB','anchors':[]})
    d['players'].append(g); d['count']=len(d['players'])
ok.append(mutate(add_stale,'Jayden Reed shape: on injured reserve, still projected','not played in two or more weeks'))

# 4. A whole position vanishing from SEVERAL teams, which is a broken feed.
def strip_qbs(d):
    teams=sorted({p['team'] for p in d['players']})[:2]
    d['players']=[p for p in d['players']
                  if not (p['team'] in teams and p['pos']=='QB')]
    d['count']=len(d['players'])
ok.append(mutate(strip_qbs,'TWO teams left with no quarterback','missing a position'))

# 5. Mass churn against the baseline.
#
# The check only fails on players who left WHILE THE MARKET STILL PRICES
# THEM, so the mutation has to drop exactly those. An earlier version sliced
# the first 60% of the list, which drops whoever happens to sit at the front
# of it; when a rebuild reordered the file that slice stopped containing
# priced players and the test silently stopped testing anything.
restore(); run()   # set a clean baseline


def churn(d):
    priced = [p for p in d['players'] if (p.get('anchors') or [])]
    victims = {p['player'] for p in priced[:max(1, int(len(priced) * 0.4))]}
    d['players'] = [p for p in d['players'] if p['player'] not in victims]
    d['count'] = len(d['players'])


ok.append(mutate(churn,
                 '40% of the PRICED board disappearing between builds',
                 'dropped while the market still prices them'))

# 6. The other half of the job: movement the market explains must NOT fail.
#
# The check fired on this for real and then stayed fired, because the baseline
# could not move while the run was failing. The prop feed re-prices every game
# week, so a hundred players lose their lines and leave the board at once. If
# that stops the deploy, the pipeline wedges on an ordinary Tuesday, which is
# exactly what happened: four days and eight consecutive failed runs.
restore(); run()   # set a clean baseline from the real population


def week_rollover():
    """Put players in the baseline that have no lines, as a finished week does."""
    bl = json.load(open(BL))
    ghosts = [f'Lastweek Player{i}' for i in range(200)]
    bl['players'] = sorted(bl['players'] + ghosts)
    json.dump(bl, open(BL, 'w'), separators=(',', ':'))


week_rollover()
code, fails = run()
# Asserted on the churn verdict alone, not on the exit code. The other checks
# are absolute and can be failing for their own reasons — the committed
# projections are older than the box scores between runs, which legitimately
# leaves players looking stale — and judging this case on the exit code would
# make it pass or fail for reasons that have nothing to do with churn.
CHURN_FAIL = ('still prices them', 'population moved')
blocked = [f for f in fails if any(k in f for k in CHURN_FAIL)]
passed = not blocked
print(f'{"ALLOWED" if passed else "BLOCKED"} a new game week: 200 players who '
      f'lost their lines leaving the board')
for f in blocked[:1]:
    print(f'           {f[:150]}')
ok.append(passed)

# 7. The other half of the thin-team rule: ONE team short must still publish.
#
# 6 December 2026. Michael Penix Jr. was expected to start for Atlanta and was
# not confirmed, so the book priced no Atlanta quarterback. That single gap
# failed the build three refreshes running, and because the commit comes after
# this check, fresh lines for all eleven games were fetched and discarded each
# time while the site served 35 hour old prices into a Sunday morning.
#
# This has to adapt to the live file rather than assume it starts clean. On
# 7 December Atlanta was STILL short a quarterback, so stripping one more
# team made two and the check correctly refused it — the first version of
# this test read that as a regression when it was the rule working. Count
# what is already short, then push the file to exactly one over and exactly
# one under the limit.
restore(); run()
TOL = 1   # verify_population.MAX_THIN_TEAMS_TOLERATED


def thin_teams(d):
    """Teams already missing a position in the unmutated file."""
    from collections import defaultdict
    need = {'QB': 1, 'RB': 1, 'WR': 2, 'TE': 1}
    have = defaultdict(lambda: defaultdict(int))
    for p in d['players']:
        have[p['team']][p['pos']] += 1
    return [f"{t} {pos}" for t, c in have.items()
            for pos, floor in need.items() if c.get(pos, 0) < floor]


def strip_qbs_from(d, n):
    """Remove quarterbacks until exactly n teams are short, if possible."""
    already = {x.split()[0] for x in thin_teams(d) if x.endswith('QB')}
    pool = sorted({p['team'] for p in d['players']} - already)
    for t in pool[:max(0, n - len(already))]:
        d['players'] = [p for p in d['players']
                        if not (p['team'] == t and p['pos'] == 'QB')]
    d['count'] = len(d['players'])


base = thin_teams(json.load(open(PR)))
print(f'   (the live file starts with {len(base)} team-position gap(s)'
      + (': ' + ', '.join(base) if base else '') + ')')

for n, expect_pass in ((TOL, True), (TOL + 1, False)):
    restore()
    d = json.load(open(PR))
    strip_qbs_from(d, n)
    got = len(thin_teams(d))
    json.dump(d, open(PR, 'w'), separators=(',', ':'))
    code, fails = run()
    blocked = [f for f in fails if 'missing a position' in f.lower()]
    passed = (not blocked) == expect_pass
    verdict = 'ALLOWED' if not blocked else 'BLOCKED'
    want = 'must publish' if expect_pass else 'must fail the build'
    print(f'   {verdict} at {got} team-position gap(s), tolerance {TOL} '
          f'— {want}: {"ok" if passed else "WRONG"}')
    ok.append(passed)

# Put the files back exactly as they were found, and do NOT run the check
# again afterwards. verify_population writes a fresh baseline every time it
# runs, so a closing run() left population_baseline.json differing from the
# committed copy by its `built` timestamp and nothing else — an identical
# player list with a new clock reading. That showed up as a dirty working
# tree after every test run and invited a stream of meaningless commits.
restore()
print()
caught = sum(ok[:5])
print(f"{caught} of 5 historical bug shapes caught; "
      f'market turnover {"allowed" if ok[5] else "WRONGLY BLOCKED"}; '
      f'thin-team tolerance {"correct both ways" if ok[6] and ok[7] else "WRONG"}')
sys.exit(0 if all(ok) else 1)

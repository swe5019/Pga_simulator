# How to build lineups with this project

What eight scored contests actually support, what they do not, and the order
to do things in. Every number here comes from a file in `data/`. Where the
evidence is thin it says so.

Scored so far: **six showdowns** (8, 9, 13, 15, 16, 19 November) and **three
main slates** (8, 15, 22 November). That is not a lot. Treat a finding backed by
five contests as a lean, not a law.

---

## Part 1 — What is established

### The thing that decides a tournament is WHICH GAME, not which shape

This is the strongest result in the data and the one that keeps repeating.

On 22 November the same construction went both ways on the same slate. A
defence paired with its own running back:

| Team | Field | Top 1% | Return |
|---|---|---|---|
| Denver, with Jonah Coleman | 3.4% | 12.7% | **3.7x** |
| Kansas City, with Emmett Johnson | 7.8% | 2.2% | **0.3x** |
| Los Angeles, with Omarion Hampton | 1.6% | 0.5% | 0.3x |

Identical shape. The Kansas City version was the single most-built stack on
the whole slate and it lost. Nothing about "DST plus your own back" was right
or wrong; Denver's game went 38-24 and Kansas City's went 34-7.

So: pick the game first. The shape is a detail you settle afterwards.

**But do not pick it off the total.** Tested on 29 November against the book's
own pre-lock fantasy-points lines, summed per game. Correlation with top-1%
share: **-0.06**, and the ranking was close to inverted at the top. Cincinnati
/ New Orleans carried the highest book total on the board at 127.8 and
finished eighth of nine, taking 85.5% of the field's ownership into 21.8% of
the top 1%, a **0.25x** return. Baltimore / Houston, which the winner went
three deep in, had a middling 98.2 and finished first at **2.31x**.

That is the second time a game-level read has pointed the wrong way (PHI/PIT
on 22 November was the first). "Which game" still decides it. Nothing yet
tells you which game in advance.

### Depth pays, and three is the threshold

Matched field share against top-1% share on the *same* construction:

| Slate | 2-man | 3-man | 4-man |
|---|---|---|---|
| 8 Nov game stacks | 1.8x | 11.7x | 22.8x |
| 15 Nov game stacks | 2.6x | 32.7x | 18.8x |
| 22 Nov team stacks | 1.5x | 2.6x | 19.5x |
| 29 Nov game stacks | 1.9x | 5.5x | 5.5x |
| **pooled game stacks** | **2.1x** | **9.1x** | **14.9x** |

*(58 stacks over three game-stack captures; 22 Nov is team stacks and is
listed for the shape, not pooled)*

**Read these ratios as directional, not literal.** The panel lists stacks
sorted by top-1% share, so everything in it is selected on having done well,
and deeper stacks have mechanically smaller field shares. Both inflate the
ratio, and more so at depth. The ordering has now held on four captures and
is the part to trust.

**A popular stack is not a worse stack.** Across 58 stacks, field share
against top-1% share correlates **+0.10** for 2-man, **+0.73** for 3-man and
**+0.19** for 4-man. All positive, same as every other popularity measure in
this file.

Field share against the *ratio* comes out at -0.32 to -0.54, and that number
is worthless: the ratio is top-1% divided by field share, so correlating it
against field share is correlating something with its own denominator, which
manufactures a negative every time. It is the same trap as dividing a win
rate by modelled ownership, recorded further down. Do not quote it.

**How popular the winner's own core was, three slates running: 0.1%, 5.4%,
1.2%.** On 8 November the winning four-stack (Love / Watson / Golden /
Douglas) was built by 0.1% of the field and took 3.4% of the top 1%. On 22
November the winner's Prescott / Lamb pair was the *chalkiest stack on the
board* at 5.4%. On 29 November Stroud / Flowers / Collins sat at 1.2%, about
the sixth most-built of 8,870, and still led the whole slate with 7.8% of the
top 1%. There is no rule here. **The stack is where you take correlation. It
is not where you take differentiation.**

The cleanest single piece of evidence is the Dallas ladder from 22 November,
because it contains the popular *and* unpopular versions of the same stack:

| Stack | Field | Top 1% | Return |
|---|---|---|---|
| Prescott + Lamb | 5.4% | 9.6% | 1.8x |
| Prescott + Pickens | 3.5% | 6.3% | 1.8x |
| Lamb + Pickens, no QB | 1.3% | 2.0% | 1.5x |
| Prescott + Spann-Ford + Lamb | 0.7% | 2.6% | 3.7x |
| **Prescott + Lamb + Pickens** | **3.1%** | **29.0%** | **9.4x** |
| Prescott + Spann-Ford + Lamb + Pickens | 0.2% | 3.9% | 19.5x |

The third player is where the payoff is, **and it has to be the right third
player**. Adding Pickens takes the stack from 1.8x to 9.4x; adding Spann-Ford
instead takes it to 3.7x.

And from the winners themselves, which is not subject to any selection
problem: both main-slate winners used a 3+ deep game stack. 8 November was
GB/NE x4, 22 November was DAL/TEN x3.

### Popular is not the same as wrong

The instinct to fade chalk is the single most expensive habit the data argues
against.

- DAL/TEN on 22 November was the **most owned game on the slate** at 191.5% of
  summed ownership, and took **407.0%** of the top 1%. Being there was correct
  *and* crowded.
- Ja'Marr Chase on 15 November was the most-owned showdown captain at 20.1%
  and returned 3.39x, the best on the board.
- Across five showdowns, the most-owned captain has been the top scorer once.
  The other four times he returned between 0.00x and 0.78x.

So the rule is not "avoid the crowd". It is: **the crowd costs you nothing
when it is right, and everything when it is wrong.** You are not paid for
being different, you are paid for being correct in a place few others were.

### Showdown: ten contests

| | 8 Nov | 9 Nov | 13 Nov | 15 Nov | 16 Nov | 19 Nov | 3 Dec | 6 Dec | 7 Dec | 10 Dec |
|---|---|---|---|---|---|---|---|---|---|---|
| Captain | Irving (RB) | Cook (RB) | Likely (TE) | Chase (WR) | Hampton (RB) | **Stroud (QB)** | Downs (WR) | **Rudolph (QB)** | Charbonnet (RB) | **NE DST** |
| Captain own | 9.7% | 13.0% | 14.3% | 20.1% | 33.3% | — | **5.3%** | **3.0%** | 20.3% | **1.3%** |
| Total ownership | 169.6% | 166.1% | 151.3% | 149.6% | 175.0% | **189.4%** | 166.3% | 161.3% | 156.9% | **148.9%** |
| Duplicates | 32 | 13 | 1 | 8 | 11 | 11 | 3 | 9 | **0** | **0** |
| Team split | 3-3 | 5-1 | 4-2 | 4-2 | 4-2 | 5-1 | 4-2 | 4-2 | 4-2 | 4-2 |

4-2 is seven of ten.

**The ownership floor has moved and the builder has not.** Summed ownership
read "149.6% to 189.4% on all eight"; the 10 December winner came in at
**148.9%**, below it. `build_showdown_lineup.py` defaults to a 150% to 190%
band, so that lineup was excluded before it was ever scored. The band is a
description of nine contests being used as a constraint on the tenth, and it
has now been wrong once. Widen it or justify it.

**Both December Monday-and-after winners were UNIQUE.** 0 duplicates on
7 and 10 December, after eight straight winners carrying 1 to 32. The file
once said "not one was a unique lineup". That now reads eight of ten.

**Winners are spending less of the cap, and the builder spends all of it.**
$48,900, $48,700, $46,400, $39,700 over the four showdowns with full lineups
on file. The 10 December winner left **$10,300 unspent, 20.6% of the cap**;
this project's entry left $400. Four points in one direction is suggestive
and not a finding, but the mechanism is real: a 19-point game has no use for
an expensive skill player, and the solver's only pressure is to fill the cap.

### Winning SCORES, and a calibration the simulation has never been scored on

| | 3 Dec | 6 Dec | 7 Dec | 10 Dec |
|---|---|---|---|---|
| Won with | 96.70 | 81.48 | **117.57** | **77.30** |

Mean 93.3. On 10 December the simulation put the median winning score at
**124.1** with a 10th percentile of 94.0, and the contest was won with
**77.30** — its own **1.8th percentile**.

One rebuilt slate cannot establish that the simulation runs high in general,
because the predicted winning score was never stored and the other three
cannot be reconstructed. It is stored now, as `winScore` in
`nfl_showdown_scenarios.json`, and printed every run. It costs nothing: the
solver already computes the winning score in every trial and was throwing it
away. Score it at eight slates.

This matters beyond bookkeeping. `build_showdown_lineup.py` ranks lineups on
P(score >= target) where target is the median of that distribution. If the
distribution is centred 30 points high, every lineup is being ranked on the
wrong question.

### A showdown lineup is a SCRIPT, not six good players

The 7 December winner is the cleanest example on file, and this project lost
to it while holding the same captain.

| Winner, 117.57 | | This project, 79.93 | |
|---|---|---|---|
| CPT Charbonnet | 44.25 | CPT Charbonnet | 44.25 |
| CeeDee Lamb | 20.90 | Smith-Njigba | 5.20 |
| AJ Barner | 16.60 | Darnold | 6.28 |
| Jason Myers (K) | 13.00 | Javonte Williams | 7.60 |
| Seattle Defense | 12.00 | Seattle Defense | 12.00 |
| Dak Prescott | 10.82 | Spann-Ford | 4.60 |

Seattle won 36-10. Every one of the winner's six pays off in that single
world: the back is captained, the kicker turns drives into field goals, the
defence feeds on a trailing offence, the tight end takes the short work, and
Dallas throws from behind, which is where Lamb's 20.90 and Prescott's 10.82
come from. **The losing team's passing game and the winning team's defence
rise together**, because the same scoreline produces both.

This project captained the same player and then filled around him with
SEATTLE's passing game, which is exactly what a run-heavy blowout does not
produce: 5.20 and 6.28. The enumerator ranked candidates by summing each
player's share of winning lineups, which is a MARGINAL measure and says
nothing about whether the six win together. Six individually good players is
not a lineup.

A late suggestion to swap the Seattle defence out for Cooper Kupp, on the
reasoning that the defence fought the Dallas bring-back, would have cost a
further **9.80 points**. That reasoning was backwards for a blowout.

**10 December is the same lesson at the other extreme of the scoreboard.**
MIN beat NE **10-9** and the contest was won with 77.30, the lowest on file.

| Winner, 77.30 | | This project, 53.91 + White | |
|---|---|---|---|
| **CPT New England Defense** | **18.00** | CPT Kirk Cousins | 11.31 |
| Justin Jefferson | 15.30 | Justin Jefferson | 15.30 |
| **Andy Borregales (K)** | **12.00** | Rhamondre Stevenson | 7.50 |
| **Minnesota Defense** | **11.00** | T.J. Hockenson | 9.80 |
| Jordan Mason | 11.00 | Jordan Addison | 10.00 |
| Jordan Addison | 10.00 | Cody White | unknown |

**Two defences and a kicker: 41.00 of 77.30, 53% of the lineup, from
$12,800.** All five of the best lineups in hindsight hold the kicker and a
defence. In a 19-point game the drives that would be touchdowns become field
goals, so **the kicker and BOTH defences are paid by one event.** That is the
same structural claim as the blowout case, pointed the other way: in a
shootout you want the two passing games, in a grind you want the two
defences and whoever kicks.

**The simulation could not see that lineup at any threshold, and the reason
was a sign error.** Our entry ranked 7th of 433,408 legal lineups; the winner
ranked 164,836th. Sweeping the target from 124.1 down through 65 never lifted
the winner above 71,587th, so a miscalibrated target was not the cause.
Kickers were drawn from an independent generator, so the New England kicker
correlated **+0.03** with total skill points in the game and went **DOWN
0.52** in the simulation's worst 5% of games. Borregales scored 12.00.

Fixed on 10 December in `kicker_model.fg_rates`. A kicker's field goals and
his own offence's touchdowns come out of the same drives, so they must move
against each other; his extra points track the touchdowns. That is close to
an identity and needs no history to assert. After the fix, measured on this
slate's own pool:

| | before | after |
|---|---|---|
| NE kicker vs total skill points | +0.03 | **−0.20** |
| MIN kicker vs total skill points | — | **−0.24** |
| NE kicker vs MIN defence | — | **+0.18** |
| NE kicker in the worst 5% of games | −0.52 | **+1.16** |
| MIN kicker in the worst 5% of games | +0.19 | **+2.52** |

The same constant-field-goal bug was in the defence model:
`opp_points = 7.0 * tds + 3.0 * FG_PER_GAME` gave every trial exactly 1.7
field goals, so a defence that held an offence scoreless still conceded 5.1
points. Both now call `fg_rates`, so the two models cannot disagree about one
game. **The direction is structural; the size is `TD_FG_TRADE = 0.5`, a
judgement no data in this repository can settle, and setting it to 0.0
restores the old behaviour exactly.** Pinned by `test_kicker_coupling.py`.

1. **The quarterback usually goes in the FLEX, but not always: 6 of 8.** On
   19 November C.J. Stroud was captained and won. The mechanism still holds
   and it explains the exception. A captain multiplies salary as well as
   score, so it buys concentration rather than value, and you want
   concentration on the widest tail; a quarterback's 90th percentile is about
   1.6x his mean against 1.9x for a top receiver. Searching every legal
   lineup on that slate beforehand, a quarterback captain was likeliest to
   clear 140 and 160 points and a receiver captain likeliest to clear 180 and
   200.

   **I read that crossover wrong and it cost all three recommended lineups.**
   I assumed a 643,587-entry field meant the target was 180-plus, so I ruled
   out the quarterback. The game finished 26-3 and the winning lineup scored
   **99.49**. The target score is set by the GAME, not by the size of the
   field:

   | Showdown | Real game total | Winning lineup |
   |---|---|---|
   | 9 Nov | 29 | 90.21 |
   | 19 Nov | 29 | 99.49 |
   | 13 Nov | 45 | 136.71 |
   | 8 Nov | 51 | 118.81 |

   So: take the target off the simulation's own distribution of winning
   scores, then pick the captain for that target. Below about 170 you want the
   quarterback's floor; above it you want a receiver's tail.
2. **Leverage goes to whoever captained the top scorer. 6 for 7, broken on
   3 December, and the exception is the useful part.**

   KC at LA. The top-scoring captain was Kenneth Walker: 28.50 captained,
   against 24.90 for Josh Downs. **Downs won anyway**, taking 43.9% of the
   top 1% against Walker's 18.3%. The reason is salary, not score. A Walker
   captaincy costs $17,100 and leaves $32,900 for five; a Downs captaincy
   costs $8,700 and leaves $41,300. The winner spent that difference on
   Walker (19.00) AND Mahomes (18.20) in the flex, so he ended up holding the
   top two scorers on the slate anyway, plus the cheap captain.

   So the rule is really about the CAPTAIN SLOT'S PRICE, and the top scorer
   satisfies it only while he is affordable. When the best scores sit on the
   two most expensive players, the captain to buy is the cheapest player who
   can plausibly reach their neighbourhood.

   Across all eight captures with captain rows, the winning captain's
   ownership ran 3.0, 4.9, 5.3, 9.7, 13.0, 14.3, 20.1 and 33.3 percent.
   **Seven of eight were under 21%.** The one time the field's most-owned
   captain won was 16 November, Derrick Henry at 33.3%, returning 0.8x. On
   3 December this project captained the most-owned player on the slate,
   which is the position that has worked once in eight.

   **6 December did NOT repeat the cheap-captain mechanism, and that matters
   because it was written up as a mechanism rather than a rule.** Mason
   Rudolph won it from $12,900, the fourth most expensive captain of
   twenty-one, at 3.0% ownership. Price and ownership came apart completely:
   the thing the winning captains share is being UNOWNED, not being cheap.

   **The captain who leads the top 1% is not always the captain who wins.**
   These two measures agreed on every capture until 6 December, when Jaylen
   Warren took 32.4% of the top 1% from 22.6% ownership while Rudolph took
   17.7% from 3.0% and won the contest. Where they disagree, remember the
   contest pays one lineup, not a tier.
3. **Winners are chalk-heavy and duplicated.** 149.6% to **189.4%** of summed
   ownership, 1 to 32 duplicates. Not one was a unique lineup.
4. **The team split is not a rule.** 4-2 three times, 5-1 twice, 3-3 once.
5. **In a blowout the winning side's defence is close to mandatory.** Houston
   Defense was 28.1% owned and appeared in **100% of the top 1%**.

### The FLEX market is efficient. The CAPTAIN market is not. This is the edge.

Pooled over every capture, correlating a player's ownership against his share
of the top 1%, per slot, per slate:

| Slot | Mean | Slates | Per slate |
|---|---|---|---|
| FLEX | **+0.52** | 9 | +0.32, +0.32, +0.49, +0.56, +0.56, +0.58, +0.59, +0.60, +0.68 |
| CPT | **+0.30** | 8 | **-0.50**, -0.05, +0.25, +0.33, +0.49, +0.58, +0.58, +0.71 |

**Every single flex slate is positive and they cluster tightly.** In the flex
slots the field knows what it is doing: popular players really do turn up in
winning lineups at about the rate their ownership implies, and fading them
costs you. The captain column is half as strong on average and swings from
-0.50 to +0.71, so on any given slate the field's captain opinion may carry
no information at all.

That is the measurement behind a rule this file already had on other grounds:
**be chalk in the five flex slots and spend the whole differentiation budget
on the captain.** The flex market is close to efficiently priced and the
captain market is the one that misprices.

It also explains the model asymmetry. Flex ownership carries 7.5 points of
error and captain ownership 3.3, yet the captain figure is the dangerous one,
because it is the only slot where being wrong about the field changes a
decision.

### Which positions the field under-rosters, pooled over all captures

Mean top-1% share minus mean ownership, same rows as above:

| | FLEX | | CPT |
|---|---|---|---|
| DST | **+10.3** (n=17) | RB | +3.3 (n=20) |
| QB | +6.3 (n=19) | TE | +2.9 (n=15) |
| K | +4.6 (n=19) | DST | +2.5 (n=7) |
| RB | +3.6 (n=35) | QB | +2.2 (n=15) |
| WR | +1.0 (n=64) | WR | +1.8 (n=34) |
| TE | **-2.7** (n=39) | K | -0.2 (n=6) |

In the FLEX the gaps are real and worth acting on: a defence turns up in
winners about half again as often as the field rosters it, and a tight end
rather less. At CAPTAIN every position sits within about three points of
neutral, so there is no positional edge in that slot — only a player one.

### Main-slate winners are NOT reliably chalky, unlike showdown winners

Do not carry finding 3 across formats. The four main-slate winners on file:

| | Total ownership | Points | Deepest game | Duplicates |
|---|---|---|---|---|
| 8 Nov | **90.6%** | 221.38 | GB/NE x4 | 0 |
| 22 Nov | **161.4%** | 219.30 | DAL/TEN x3 | 0 |
| 29 Nov | **109.5%** | 217.64 | BAL/HOU x3 | 0 |
| 6 Dec | **96.4%** | 213.30 | **WAS/TEN x2** | 0 |

Across nine roster slots, 90.6% is an average of 10% per player: genuinely
contrarian. 161.4% is about 18%: moderately chalky. Four observations spread
over a 70-point range are not a band, and the showdown band does not
transfer. **Stop looking for a target ownership number on main slates.**

**6 December broke the depth finding.** Three for three the winner had gone
three or more deep in one game. The $1,000,000 winner on 6 December went
**two**, Cam Ward with Carnell Tate, and spread the other seven slots across
seven more games. That is now three of four, and the exception took the
largest prize on file. Depth is a way to win, not a requirement.

What it did instead was buy two cheap receivers who massively beat their
price: Pat Bryant at $3,900 scored 34.50 on 1.4% ownership, Carnell Tate at
$6,000 scored 33.70 on 3.8%. The game-stack panel agrees that depth was not
the route: the best field share for any three-plus stack on the slate was
0.7%, and it took 0.3% of the top 1%.

Uniqueness is now **four for four** and is the one column that has never
broken.

Note also how little the winning score moved: 221.38, 219.30, 217.64, 213.30,
across slates of 9 to 11 games. **An eight point range against a 70 point
ownership range.** That is the number worth treating as a target when pricing
a lineup (Step 5).

### Bin by what the MODEL said, never by what happened

This is a methodology rule and it is here because this project got it wrong
on 12 December and nearly shipped a change off it.

Five main slates now have both a pre-lock projection in
`data/ownership_history` and a transcribed capture, 409 matched players.
Grouping the error by **actual** ownership says the model under-calls chalk,
a clean monotone gradient from −5.4 at 30%+ to +0.8 below 5%. Grouping the
same 409 rows by **projected** ownership says the opposite: +21.8 at 30%+,
−2.3 below 5%.

Both tables are arithmetically correct. Only the second one answers a
question you can act on. **Conditioning on the outcome makes any noisy
predictor look low at the top**, because a player who actually came in at 40%
was partly lucky to get there, so this is regression to the mean and not a
bias. Before reporting that a model is biased somewhere, check which variable
the bin was cut on.

**This objection applies to the showdown captain finding too.** "The chalk
captain is under-called on ten of ten" selects the captain by his ACTUAL
ownership, which is the contaminated direction. The finding may survive,
because ten of ten in one direction is a lot to explain by regression alone
and the misses are large, but it has not been tested the clean way. Do that
before building anything else on it.

### The edge has two halves and they fail independently

A leverage play needs two things to be true at once: the field has to be off
the player, and the player has to go off. The project predicts those with two
different machines, and 29 November is the clean case where exactly one broke.

Rhamondre Stevenson went **4.8% owned to 73.2% of the top 1%**, a 15.3x ratio
and the biggest recorded on any main slate. The ownership model had him at
6.5% against 4.8% actual: a good read, arguably the best single read on the
board. His projection was **14.52 and he scored 45.00**.

So the failure was not "who will be cheap". It was "what can he do". That is
worth keeping straight, because the instinct after a miss is to blame the
ownership model, which here was right. When a 15x play goes by, check which
half missed before fixing anything.

### The two ownership markets are not the same market

Captain ownership sums to 100% across a showdown slate; flex sums to 500%.
Of the 45 players appearing in both on the same slate, the ratio between their
two shares runs from **1.4 to 32**. As a power law on salary the captain
market has an exponent near **3.3** and the flex market near **1.46**. One is
steep and winner-take-most; the other is nearly flat. The field captains
expensive skill players and flexes everybody else — a flexed quarterback
averages 50.8% against 16 to 23% for every other position at comparable money.

### Main-slate ownership RMSE, week by week

**This is the number to watch.** Regenerate it with
`python3 tools/score_ownership.py --markdown` after every capture and paste
the result over the table below. Do not hand-edit the figures.

| Slate | Source | n | **RMSE** | MSE | MAE | Bias |
|---|---|---|---|---|---|---|
| 2026-11-08 | board | 89 | **4.73** | 22.4 | 3.04 | -0.41 |
| 2026-11-15 | board | 100 | **5.44** | 29.6 | 2.94 | -0.45 |
| 2026-11-22 | board | 81 | **6.42** | 41.3 | 3.87 | -1.04 |
| 2026-11-29 | archive | 57 | **7.24** | 52.5 | 4.91 | -1.96 |
| 2026-12-06 | archive | 82 | **6.06** | 36.7 | 4.13 | -0.10 |
| **Pooled** | | **409** | **5.91** | 35.0 | 3.66 | -0.70 |

Predicting the slate average for everybody gives RMSE 8.35, so the model
explains **49.9% of the variance** in ownership. RMSE is in ownership
points, so 5.91 reads as "typically about six points off".

The 13 December ownership-cap fix moved only 15 November, 5.50 to 5.44,
because that is the only archived board where anybody reached the cap. Its
real effect is on live boards, where one blown projection used to deflate
an entire position.

**Why RMSE rather than the mean absolute error this file used to quote.**
The error is not spread evenly, and the part that decides a lineup is the
part a mean absolute error hides:

| Actual ownership | n | RMSE | share of squared error |
|---|---|---|---|
| 30%+ | 12 | **18.14** | 27.5% |
| 20 to 30% | 23 | 9.35 | 14.0% |
| 10 to 20% | 64 | 7.28 | 23.6% |
| 5 to 10% | 112 | 4.28 | 14.3% |
| under 5% | 198 | 3.86 | 20.6% |

Twelve players carry 27.5% of the squared error; the 310 owned under 10% are
76% of the rows and 34.9% of it. Blow a call on the chalk and MAE barely
moves. **Both are printed, but track RMSE.**

**The Source column is not decoration.**
- `board` re-scores `data/boards/board_<date>.json`, the model's INPUT as it
  stood before lock, through today's `ownership()`. That row moves when the
  model changes, which is what makes it a test of the model.
- `archive` uses stored OUTPUT percentages, frozen at whatever model made
  them. Those rows cannot answer "how would today's model do".

On 12 December a temperature rise fitted on archived percentages looked
worth 0.8 points across five slates and was reverted: three of the archives
predated the 23 November temperature change, so the fit was largely
re-deriving a rise that had already shipped. `build_nfl_slate.py` archives
the board on every run from 12 December, so the archive rows should
disappear over time. **Do not compare an archive row to a board row and call
the difference a trend.**

A rise from 4.73 to 7.24 across the five looks like drift and may not be:
the first three are board rows and the last two are archive rows, and that
confound cannot be separated until boards exist for 29 November and
6 December, which they never will.

### How much to trust each model

| Model | Mean error | Against baseline | Notes |
|---|---|---|---|
| Main-slate ownership | **3.66 pts** MAE, **5.93** RMSE | 8.35 RMSE | 409 players, 5 contests; see the table above |
| Showdown captain ownership | **3.4 pts** | 5.7 | 45 captains, 5 contests |
| Showdown flex ownership | **7.5 pts** | 12.2 | 98 players, about a third of a typical value |

The 3.25 main-slate figure quoted here before was MAE over the three board
slates only, and `test_ownership_calibration.py` still pins that number on
those three. Adding 29 November and 6 December takes MAE to 3.66.

**The captain figure is an average over a board, and the board is mostly
players nobody captains.** Scored on 3 December it came in at 2.85 over 22
captains, better than published. Split by salary it is a different story:

| | n | mean absolute error |
|---|---|---|
| five most expensive captains | 5 | **8.35** |
| next five | 5 | 1.88 |
| the other twelve | 12 | 0.95 |

**HOW TO SCORE A CAPTAIN MODEL, because two obvious ways are both wrong.**
The captures list the captains carrying meaningful ownership and leave out
the rest, which is minimal; their captain columns sum to 62% to 99%. That is
deliberate and correct transcription, not missing data. But it means:

- normalising the model to 100% over only the listed players hands those few
  the mass the whole pool should share, and
- rescaling the model to the captured share does the same thing more subtly,
  redistributing the absent players' mass in proportion to weights the model
  already assigned.

Both inflate predictions, and the inflation points the same way as the
model's real defect, so for weeks both hid it. **Predict over the WHOLE slate
pool, which the FLEX rows of the same capture give, then compare only the
captains listed.** Every capture now carries that instruction in its header.

Scored that way, the market term is still a clear win: **3.10 to 2.86**
pooled over 94 captains, and on the two fullest captures 2.84 to 2.05 and
2.13 to 1.97.

**And the real defect is far worse than any of this suggested.** The chalk
captain is UNDER-CALLED ON TEN SLATES OUT OF TEN. Not two slates, not a
tendency: every single one, same direction. A mean over twenty captains hides
it completely, because fifteen of them sit at 0 to 5% and are trivial to
predict.

**10 December made it ten.** Justin Jefferson, the model's own number one
captain: modelled **17.8%**, actual **30.3%**, a miss of **-12.5** and the
second highest captain ownership on file. The user declined to captain him
on the grounds that a figure at rank 1 could not be trusted, and was right by
12.5 points.

**But that slate also draws the distinction this section had been blurring.**
Captaining Jefferson was CORRECT. He scored 22.95, the most of any captain on
the board, and took **99.8% of the top 1%**; every one of the twelve lineups
that beat the winner captained him. The winner reached first place from the
remaining 0.2%, on a 10-9 game nobody could have required.

So: **a misprojected ownership figure is a reason to distrust the number, not
a reason to avoid the player.** Those are different decisions and only the
first is supported. Fading the model's top captain on principle would have
given up the best captain on the board. What the bias justifies is refusing
to *price* a lineup off that figure, nothing more.

**DO NOT GIVE A RANGE FOR A CAPTAIN'S OWNERSHIP OFF THIS MODEL.** On
7 December the user asked whether Charbonnet would come in above his
modelled 8.0%, as Corum had. The answer given was 8% to 13%, on the grounds
that the bias lives at model ranks 2 and 3 while Charbonnet sat at rank 7,
and that no player ranked 6th to 9th had ever exceeded 15% in 22
observations. **He came in at 20.3%**, the field's second most-captained
player, and the miss of -12.3 was larger than Corum's -9.9. The user's
instinct was right and the model's defence of itself was wrong.

The error at rank 7 is now **-3.6 mean and -17.3 at worst**, where before
that slate it read -0.8 and -5.3. Twenty-two observations of a quiet rank
said nothing about the twenty-third. Quote the number, say it has been low
on ten of ten, and give no interval.

**Replicated on 6 December**, HOU at PIT: 4.93 on the five most expensive,
1.87 on the next five, 1.10 on the rest. Two slates, same shape, error at the
top four to eight times the error anywhere else.

**And the miss has a direction.** On all eight captures, the chalkiest
captain the field actually produced has landed between **17.6% and 33.3%**,
mean 23.9. The model's guess for that same player has ranged 9.7% to 28.9%,
and it has UNDER-called him six times out of eight, mean **-4.3 points**. The
further down the salary list he sits, the worse it gets: salary rank 1 or 2
errs by -6.4 to +4.2, rank 3 by -5.3 and -11.0, rank 5 by -12.6.

**TWO FIXES WERE TESTED ON ALL EIGHT SLATES AND NEITHER SHIPPED.**
- *Lower the exponent.* The top of the real captain market is flatter than
  `** 3.3`. In sample the best exponent is 2.6. Leave one slate out, it is
  worth **3.653 to 3.587**, which is noise on a 3.6 point error; the eight
  folds pick four different exponents (2.5 to 2.8); and the tier that matters
  barely moves, 6.46 to 6.06. One fold gets clearly worse.
- *Multiply by position.* The pooled residuals look promising, with defences
  at 2.84x the model and quarterbacks at 0.64x, and all eight folds agree on
  QB 0.6 and DST 1.6. Out of sample it is worth **3.653 to 3.643**, nothing,
  and 22 November degrades from 7.81 to 9.03. The positions it fits well are
  the ones with few captains; the error lives at the top of the salary list,
  which is mostly backs and receivers.

**THREE MORE WERE TESTED ON 7 DECEMBER with full-pool scoring. None shipped,
but the last one is the strongest lead in the file.**
- *Refit the exponent against correct scoring.* The shipped 1.8/0.4 is
  already optimal: 2.813 against 2.832 for a refit. And the bias survives at
  the best possible exponent, -9.01 on 8 of 8. **No power law on price and
  market expectation can fix this.**
- *Boost whatever the model ranks first.* Worse at every strength, 2.813 to
  2.952 to 3.165 to 3.480, and the bias does not move. The reason is brutal:
  **the model's top captain is the field's top captain on 1 slate out of 8.**
  It ranks the right player 2nd or 3rd on the other seven, so it is close,
  but boosting its first choice boosts the wrong man.
- *Position multipliers, third attempt, full-pool scoring.* In sample this
  WORKS and works well: with QB 0.8 and RB 1.3 the model's top pick becomes
  the field's top pick on **5 of 8** instead of 1 of 8, and the bias improves
  from -9.47 to -7.33. Out of sample it still fails, 2.919 against 2.813,
  because the folds cannot agree on the multipliers (QB 0.6 to 1.0, RB 1.0
  to 1.3).

  That combination — a large, coherent in-sample effect that will not
  replicate across folds — is what a real effect measured on too little data
  looks like. The composition says the same thing: the model picks a
  quarterback first on 5 of 8 slates, the field picks a running back first on
  4 of 8. **This is the thing to retest at fifteen or twenty slates**, and it
  is the only candidate so far that has moved the ordering at all.

**TWO WERE TESTED EARLIER, with scoring that is now known to be wrong, and
neither shipped either.**
- *Read the level off the empirical curve.* Actual captain ownership by rank
  is remarkably stable across the two complete captures: 22.3/22.6 for the
  top captain, 14.3/16.5 for the second, 11.2/14.4 for the third. So order
  with the model and assign levels from that curve. It is WORSE: 2.52
  against 2.07, and 2.20 against 1.97. Calibrating levels cannot help while
  the ordering is wrong, and the ordering is wrong exactly at the top.
- *Position multipliers, re-tested properly.* 2.761 against 2.821 pooled,
  and a wash on the complete captures. The folds still disagree, picking QB
  0.7 or 1.0 and RB 1.0 or 1.4.

**The ordering error has a shape, and it is the same both times.** On the two
complete slates the model's top captain was a QUARTERBACK and the field's was
a RUNNING BACK:

| | Model says | Field actually |
|---|---|---|
| 3 Dec | Mahomes 15.4%, Stafford 13.6% | **Corum 22.3%**, Mahomes 14.3% |
| 6 Dec | Stroud 16.5%, Collins 14.4% | **Warren 22.6%**, Stroud 16.5% |

The real chalk captain was ranked THIRD by the model both times. Quarterbacks
carry the top salaries on a showdown slate, so a price-led model puts them
first, and the field does not captain them: it flexes them. Flex quarterback
ownership averages 45.4% against 12.5% at captain.

**So this is an ORDERING problem, not a scale one, and that is why neither
worked.** Every monotone function of salary produces the same ranking. No
exponent can put Jaylen Warren, fifth by price on 6 December, above Stroud
and Collins; none can put Blake Corum, fifth by price on 3 December, first.
Fixing it needs an input the model does not have, which is who the field
believes will actually touch the ball. Until then, treat a captain ownership
figure in the top five by price as a guess.

The model is `salary ** 3.3`, so it ranks captains by price alone, and at the
top of the board price stops carrying the information:

| Player | Salary rank | Model rank | ACTUAL rank |
|---|---|---|---|
| Kenneth Walker | 1 | 1 | 3 |
| Emmett Johnson | 2 | 2 | **14** |
| Patrick Mahomes | 3 | 3 | 2 |
| Matthew Stafford | 4 | 4 | **9** |
| Blake Corum | 5 | 5 | **1** |

Emmett Johnson was the second most expensive player on the slate and 1.7%
captained. Blake Corum was fifth and 22.3%. The field can tell a lead back
from a priced-up one and this model cannot, because salary is all it reads.
**Do not build a lineup on a captain ownership figure in the top five by
price.** Below that tier it is worth trusting.

Read all three in bands, never as figures. None will tell you 18% from 24%.

**The main-slate figure above is measured over whole boards, tail included.**
Scored on only the top of each position list, which is the hard part, 29 Nov
came in at 5.82 against a 6.95 baseline with +0.60 correlation. Both numbers
are real; they measure different jobs. Use 3.25 to judge the model, and
expect something nearer 6 when you are looking at the twenty players you are
actually choosing between.

**The one calibration defect that has now replicated.** The model under-fills
the 15-to-30% band: **-10.7** points on 22 Nov, **-8.0** on 29 Nov. Raising
the softmax temperature x1.40 narrowed it and did not close it. Two slates,
same sign, same region.

**Why that defect is dangerous rather than merely inaccurate.** On 29 Nov the
four largest under-predictions were Skattebo (16 vs 34), Chase Brown (8 vs
23), Lawrence (6 vs 19) and Daniels (6 vs 19). Every one of them busted, so
the error cost nothing in points. It costs money a different way: the model
would have offered Skattebo at 15.6% as a *differentiator* while a third of
the field was on him. Uniqueness is the one thing all three main-slate
winners share, and this is precisely the error that takes it away without
telling you. **Before locking, sanity-check any player the model calls
moderately owned but the price and the narrative call obvious.** That check
is cheap and the model will not do it for you.

**Never divide a win rate by a modelled ownership to make a leverage number.**
Tested: on the two showdowns where it could be checked, that division ranked
the actual winning captain 12th of 21 and 20th of 23, against 1st and 10th for
the raw win rate alone. The models are monotone in salary, so the ratio
collapses toward "win rate per dollar" and promotes cheap players who do not
win.

---

## Part 2 — What is NOT established

Be honest about these; several have already cost real money.

- **The anchor fitter can produce internally incoherent players, and it has
  wrecked the board three weeks running.** Every prop is fitted to its own
  PROBABILITY with nothing tying the stats to each other, so a low-sample
  player can match all four of his lines and still come out impossible.
  Anthony Gould on 20 December: 32.6 simulated targets against a 4.5 line,
  0.53 receptions, 90.3 receiving yards. Thirty-two targets and half a
  reception cannot both be true. He projected 18.3 against the book's own
  fantasy line of 5.2, a **3.55x** overshoot, and landed at the 75%
  ownership cap. Same player, same failure on 6 and 13 December; Sione Vaki
  on 13 December was the same shape at 2.14x.

  The board now warns at 1.6x (`FP_LINE_SLACK`) and the cap redistributes,
  so one blown player no longer deflates a whole position. Neither fixes the
  projection. **A consistency constraint between a player's own stats is the
  real fix and has not been built.** Until it is, read the warning list
  before trusting any build.

- **The book's fantasy line beats our projection, and a blend beats both.**
  Measured 20 December over 480 player-slates across six main slates that
  have our archived projection, the book's Fantasy Points line and an actual
  DraftKings score. The book alone is better than us on MAE at EVERY ratio
  band, including where the two broadly agree.

  Blending survives leaving a slate out, but the two error measures want
  very different weights:

  | fitted on | weight on OUR projection | pooled, out of sample | folds better |
  |---|---|---|---|
  | MAE | 0.30 | 6.414 → **6.088** | 5 of 6 |
  | RMSE | 0.65 to 0.75 | 8.056 → **7.955** | **6 of 6** |

  That split is informative rather than contradictory: the book is better
  through the middle of the distribution, where MAE lives, and our
  simulation carries the tail better, where RMSE lives. **A tournament pays
  the tail, so RMSE is the metric that matters here**, and it wants roughly
  two thirds ours. The gain at that weight is real but small, 1.3%.

  NOT SHIPPED, deliberately. It was found hours before a lock, it touches
  the core projection, and only **29% of projected players have a book
  fantasy line at all**, so it would make the board inconsistent between
  players who have one and players who do not. It also would NOT have
  fixed Gould: at 0.65 he still reads 13.7 against the book's 5.2. Evaluate
  it properly, decide what to do about the uncovered 71%, and only then
  ship. The x1.60 temperature in `build_nfl_slate.py` is the cautionary
  tale for fitting something like this in a hurry.

- **Kickers are now modelled, but only to the extent of being unbiased.**
  This gap cost 19 November, when Ka'imi Fairbairn was 35.1% owned and in
  **100% of the top 1%** while the project could not see the slot at all.
  `tools/kicker_model.py` now prices them from the book's own kicking points
  market. Over the nine kickers on file it is unbiased, projecting 7.67
  against an actual 7.67. It is NOT shown to rank kickers better than a flat
  average, and nine observations have no power to show that either way: real
  kicker scores carry about 2.3 points of noise against 1.1 of genuine spread,
  so a perfect model would average 1.83 points of error and a flat average
  2.03. Treat a kicker projection as "roughly this many points", never as a
  reason to prefer one kicker over another by half a point.
- **Kickers are uncorrelated with everything else in the simulation**, because
  they are priced from their own markets rather than simulated jointly. That
  understates their upside in a field-goal game and their downside in a
  shootout, since a touchdown costs a kicker three points and pays him one.
  This is the next thing to fix.
- **No lineup-level field model.** Summing the slot ownerships gives a
  lineup's field share, which is the unit contests report. It does **not** give
  the chance anybody built that exact lineup, because entries are stacked, not
  drawn independently. Duplicate counts are not predictable yet.
- **Projections can be badly wrong on thin history.** Joe Milton III projected
  28.5 points off two effective games and scored 6.34. That one projection
  also inverted the whole field model for 22 November.
- **The game-level field model inverted once.** It called PHI/PIT the most
  crowded game; it finished least owned of ten, 8.4% of ownership and 1.0% of
  the top 1%. Caused by Milton. Treat the leverage and field columns on the
  scenarios page as the least reliable thing in the project.
- **Scheduled refreshes are unreliable.** On 22 November none of the three
  Sunday pre-lock cron runs fired, leaving the data 15.7 hours stale with
  under an hour to lock.
- **You cannot tell correct chalk from incorrect chalk. Five ways tested, all
  noise.** On 29 November the field was 29.4% on Ja'Marr Chase (2.50 points,
  1.1% of the top 1%), 34.4% on Justin Jefferson and 34.1% on Cam Skattebo,
  and 41.1% on Chris Rodriguez Jr., who returned 1.37x. Everything below was
  computed from files written at 02:12Z against an 18:00Z lock:
  1. *The book's own fantasy-points line beats our projection.* It does not.
     Our projection scored 6.74 mean error against the book's 7.44 over 45
     players. Worse, the five biggest disagreements contained the slate's
     worst bust (Chase, ours +7.4 over the book) **and** two of its best plays
     (Smith-Njigba +7.5, Flowers +6.8). The gap has no sign.
  2. *Ownership above what salary implies marks the field's opinion.* Fitted
     as a power law, the residual of MODELLED ownership against salary
     correlates **-0.06** with realised leverage. Using actual ownership,
     which you cannot have pre-lock, it reaches only -0.28, and its four most
     "over-owned" players were Hockenson, Cameron, Rodriguez and Meyers, all
     of whom beat their ownership.
  3. *Game total.* See Part 1: **-0.06**, inverted at the top.
  4. *Fade the top ownership band.* 29 Nov supports it, the other three
     slates refuse it. Ratio of top-1% share to field share in the 25%+ band:
     1.18x, 1.29x, 1.64x, 0.73x. Pooled over 13 players, **1.15x**. Heavy
     chalk is mildly GOOD on the record so far. 29 Nov is the outlier.
  5. *Carry more cheap players.* All three winners held exactly four players
     under 8% owned, which looks like a signature until you work out that the
     average entry holds about 3.2 to 4.0. The count is not the edge; what
     those four returned was (48%, 35% and 54% of the winning score), and
     that is an outcome, not a decision.

  The flat fact underneath: of the 12 players owned 19% or more on 29 Nov,
  **5 beat their ownership in the top 1% and 7 did not**. A coin flip is what
  an efficient field looks like. Stop trying to call it.
- **A backup quarterback does NOT help his running backs. Tested and
  refuted, in the direction that matters most.** The idea came from 29
  November, where Stevenson (Tommy DeVito, $4,600) and Hampton (DJ
  Uiagalelei, $4,300) were in the same game behind backups and both went
  off. Measured over 1,448 team-weeks in 2024, 2025 and 2026, of which 271
  were started by someone other than the team's season-long primary:
  - team run rate, carries over carries plus dropbacks: **39.60% behind a
    backup against 39.87% behind the primary**, t = -0.39. No effect.
  - running back points against that back's own season average: **-0.33
    against +0.07**, t = -1.15.
  - the only number a tournament cares about, a startable back reaching 20
    points: **12.4% behind a backup against 18.1%**, t = **-2.89**. Worse,
    and significantly so.

  The intuition fails because it only counts one side. A weak passer does
  push a team toward the run, but he also makes the team trail, and trailing
  forces throwing. Those cancel on run rate, and what remains is a worse
  offence with fewer scoring chances, which costs the tail most of all.
  Stevenson's 45.00 happened DESPITE DeVito. `tools/study_backup_qb.py`
  re-runs it as weeks arrive.
- **Weather is not modelled anywhere, and it reaches the numbers only if the
  book has already priced it.** There is no weather variable in the project;
  `nfl-projections.html` says so under "What this does not know". That is
  less damaging than it sounds, because the props set the LOCATION of every
  projection and the market prices weather itself: our projections correlate
  **+0.918** with the book's own fantasy-points lines. So the route exists,
  but it has two conditions, and both have to be checked on the day.
  1. *The props must be current.* On 6 December they were 35 hours old at
     midday on a slate with rain about. See the note on the population gate.
  2. *The book must actually have moved.* On 6 December it had not. Total
     priced passing yards per game, Friday night against 14:41Z Sunday: the
     largest cut on the board was CIN/CLE at **-12 yards**, about 3%, and
     ten of thirteen games moved by two yards or less. Whatever the forecast
     said, no weather adjustment was in the prices yet.

  Untested, and flagged rather than claimed: the FIELD reacts to weather
  behaviourally, fading a wet game whether or not the lines move. If that
  reaction is larger than the book's, the ownership model will over-predict
  ownership on those passing players, since it only sees what the market
  sees. There is no weather data here to test it with.
- **Nothing in this project has ever seen a point spread or a game total.**
  The props come from Underdog Fantasy's over_under_lines endpoint, which
  sells player props and nothing else, and the DraftKings feed carries no
  lines either. Summing a team's de-vigged fantasy-points lines is the only
  available proxy and it breaks exactly where it is needed: on 29 November
  LAC/NE had three priced players against CIN/NO's eleven, so its "team
  total" of 10.6 measures how little the book had posted by 02:12, not how
  good the team was.

  This is worth more than the question that raised it. Part 1 says the game
  decides the tournament and that nothing yet tells you which game. A total
  and a spread are the first things anybody would try, and they have never
  been in the data. **Getting them is the highest-value missing input in the
  project**, ahead of any further tuning of the ownership model.
- **Possibly thin tails, nowhere near proven.** On 29 Nov, 4 of 37 scored
  players (10.8%) beat 2.2x their projection, where the sim's top-decile mean
  implies roughly 4 to 5%. That is 1.2 standard errors on a single slate of
  selected players, so **nothing was changed on it**. Re-measure it on the
  next three captures before touching a distribution. The centre of the
  projection is sound either way: median actual/projected was 1.01x.

---

## Part 3 — The process

### Step 0. Check the data before you look at a single number

This step has caught more money than any model in the project.

1. **How old are the props?** `data/nfl_props.json` carries `built`. If it is
   more than a few hours old on a game day, trigger `fetch-props.yml` by hand
   and wait. Do not trust the cron.
2. **Who has no markets?** Any non-defence player priced $4,000 or more with
   zero prop anchors. Across three contests, **23 of 23 such players went
   unrostered** against 93% of the 43 who had markets. They are almost always
   out, and their projection is a role prior with nothing behind it. This has
   bitten three times: Justin Jefferson, Alec Pierce, Wan'Dale Robinson.
3. **What got pulled?** Run `tools/detect_pulled_markets.py`. A book removing
   a player's volume markets usually means news is coming. Their modelled
   ownership is biased low, so they look contrarian when they are the
   opposite.
4. **Anything with a huge projection and thin history?** Cross-check against
   the player's own market lines. Milton's projection sat 15.1 points above
   what his anchors implied, the largest gap on the slate.

### Step 1. Pick the game

Use the **optimum column** on the scenarios page, which is pure simulation and
does not touch the field model, together with summed projected scoring by
game, which is the one quantity measured to predict a game's top-1% share
(+0.41, see step 3). On 22 November DAL/TEN had the highest summed projection on
the slate (253.9) and the top two entries in the optimum column, and it took
407% of the top 1%.

Do **not** pick the game by the leverage or field columns yet. That is the
part that inverted.

### Step 2. Go three deep in it, minimum

Two is not enough: 2-man stacks return 1.5x to 3.2x and that is before the
selection bias is taken out. Three is the threshold in every dataset, and
three of the four main-slate winners went three or four.

Get the correlation right, not just the count: quarterback plus his own pass
catchers plus a bring-back from the other side. Prescott + Lamb + Pickens
returned 9.4x; Prescott + Spann-Ford + Lamb returned 3.7x. Same depth.

**But it is a default, not a law, and 6 December is the counterexample.**
That $1,000,000 winner went two deep and spread the rest over seven games.
The slate is the reason: no deep stack worked on it at all, the best field
share for any three-plus combination being 0.7% for 0.3% of the top 1%.
What won instead was two sub-4%-owned receivers at $3,900 and $6,000 who
each scored over 33.

So the rule behind the rule is **correlated upside per dollar**, and depth is
the usual way to buy it. When the slate offers cheap players with real roles
and the stacks are all expensive, take the cheap players. Check the
game-stack panel before assuming depth is available.

### Step 3. Do not try to out-pick the field one player at a time

An earlier version of this step said "fade a player when the simulation
disagrees with his price". That is not executable and the data does not
support it. Tested across all 270 labelled players, against how much more
represented a player was in the top 1% than in the field overall:

| Pre-lock quantity | Correlation |
|---|---|
| points per $1,000, which is what the field prices on | +0.08 |
| **ceiling** per $1,000 | +0.07 |
| ceiling divided by mean, the shape of the upside | −0.01 |
| the board's boom rate | +0.13 |
| salary | +0.05 |

Nothing. Splitting each ownership band by ceiling per dollar separates the
halves by about a point, and in two of three bands it points the wrong way.
There is no measurable signal here, and the reason is partly structural: the
ownership model is itself built from projection over salary, so comparing the
simulation to the price is close to comparing the model to itself.

**The same question at the GAME level does have an answer.** Summed projected
scoring for a game correlates **+0.41** with that game's share of the top 1%,
five times the best player-level number:

| | Captured share of all top-1% | A random pick would get |
|---|---|---|
| Top game by projection | 34.5% | 9% |
| Top 2 games | 37.9% | 18% |
| **Top 3 games** | **47.7%** | 27% |
| Top 4 games | 53.6% | 36% |

And the single best game of the slate was inside the top three by projection
**all three times**: GB/NE ranked 3rd, DAL/SF 1st, DAL/TEN 1st.

Note the top-1 row is unreliable: on 8 November the highest-projected game
returned 7% while the third-ranked one returned 150%. Three is the robust
number, one is a coin flip.

So the practical rule is the opposite of player picking. **Choose two or three
games from the top of the projection list, then take whoever that game's
correlation hands you, chalk or not.** Prescott at 21.7% and Lamb at 33.1%
were both chalk on 22 November and both correct. The decision that carries
information is which game; the players inside it are mostly determined once
you have chosen.

### Step 3b. Do not override the tool's script-conditional output with a pattern

This is the mistake that lost 19 November, and it is worth its own step.

The showdown page splits its results by game script. For IND at HOU its
blowout bucket, 33.2% of simulated games, had **"CPT QB, 5-1 HOU"** as the
top shape at 22%, with Stroud as the captain in 41% of those games. The game
was a blowout. The winner was 5-1 Houston with Stroud captained. The tool
named the winning construction before lock.

I discarded it because five previous contests had never seen a quarterback
captained, and built three lineups that scored 76.06, 72.86 and 65.46 against
the winner's 99.49.

A cross-contest pattern is a prior over all game scripts. The script-bucket
output is conditional on the one in front of you. When they disagree, the
conditional one is the one that knows something.

### Step 3c. Show EVERY game the tool built. Narrowing is overriding.

Step 3b forbids contradicting the tool. It did not forbid quietly showing
less of it, and that turns out to be the same mistake with better manners.

6 December. `build_structured_lineup.py` was run across all eleven games and
its output was in hand. Three games were then picked out by eye and built by
hand, on the rule "which game holds the single highest win multiple". That is
choosing a game by one player, which Step 3 says is noise. GB/NO was dropped,
and the user asked about it unprompted.

The cost was measurable and ran the wrong way the whole time:

  the tool's eleven builds        rarity 9.57 to 10.22
  the three hand-built ones       rarity 8.68, 8.84, 9.17

Every hand-built lineup was worse than every tool-built one, on the metric
established the day before. The dropped game, GB/NO, had the **lowest summed
ownership of any clean build on the board** at 103.1% against 112 to 126%
elsewhere, and carried no thin-history player. The game that was led with,
ARI/PHI, carried three.

The ceilings across all eleven games spanned 10.9 points, about 4%. The tool
cannot separate games and says so. Selecting three of them invents a ranking
the data does not support and hides the one real signal, which was ownership.

So: enumerate every game, print every game, and let the person choose. A
shortlist is a claim that the games differ. On this evidence they do not.

### Step 4. Spend your differentiation on ONE decision

Showdown makes this explicit: all five winners were chalk in five slots and
different in exactly one, the captain. On a main slate the equivalent is the
bring-back or the last flex. The 22 November winner ran Prescott and Lamb,
both chalk, with Chimere Dike at 3.3% as the third piece.

Being strange in six places does not multiply your edge, it just lowers your
score.

### Step 5. Price the whole lineup before you lock

Add up every slot's modelled ownership.

- **Showdown**: ten winners have landed between **148.9% and 189.4%**.
  Outside that, ask why. On 19 November a build whose captain was owned 0.5%
  priced out at 198.3% once the flex was counted, because its five other slots
  were the most crowded in the game. It looked contrarian and was the opposite.
  The floor moved on 10 December, so treat the band as a description that has
  already been broken once rather than as a rule. `build_showdown_lineup.py`
  enforces 150% to 190% by default and would have excluded that winner.
- **Main slate**: two winners at 90.6% and 161.4%. No band yet. Use the number
  to catch an accident, not to hit a target.

**Then price the SCRIPT, not just the ownership.** Four showdowns on file
were won at 96.70, 81.48, 117.57 and 77.30, and the two extremes wanted
opposite rosters: the 36-10 blowout paid the winning team's back and defence
plus the losing team's passing game, the 10-9 grind paid both defences and a
kicker. Read the simulation's own winning-score distribution, now printed on
every run and stored as `winScore`, and check your six against the end of it
you are actually targeting. **On 10 December that distribution was itself
30 points high**, so treat its median as a number under test, not a given.

### Step 6. Capture the result

Every contest you transcribe makes the next week's models measurably better.
Three slates took the ownership model from 3.97 to 3.25 mean absolute error,
and five now put it at 5.93 RMSE. The highest-value things to capture, in
order:

1. Main-slate field exposure by position, with the top 20/10/1% columns.
2. The winning lineup with per-player ownership.
3. Team stacks and game stacks panels.
4. For showdowns, the captain market all the way down the tail — the low-owned
   rows are exactly the ones every capture so far has been missing, and the
   captain model's weakest point is how concentrated a market gets.

**Then score it, in this order.** Both steps, every week.

1. Check the transcription against the box scores before trusting a number
   off it. Every score should rebuild exactly from `data/nfl_<season>.json`
   under DraftKings scoring. Note that the feed's own `fp` column is NOT
   DraftKings: `fetch_nfl.ppr_points` charges 2 per interception and per
   fumble lost where DK charges 1, and omits the 100 and 300 yard bonuses,
   so a screenshot legitimately reads up to 5 points above the feed for a
   quarterback. A difference that is not 0, 3 or 6, or explained by a two
   point conversion, is a transcription error.
2. Run `python3 tools/score_ownership.py --markdown` and paste the result
   over the RMSE table in Part 1. That table is the record of whether any of
   this is working, and it is worthless if it is updated by hand or updated
   late.

---

## The short version

Check the data first, every time. Pick two or three games off the top of the
projection list, because that is the only decision with measurable signal in
it: +0.41 at game level against +0.13 for the best player-level number anyone
here has found. Go three deep with real correlation. Take whoever those games
hand you, chalk included. Be different in one place, not six. Add up the
ownership before you lock.

On a showdown, pick the SCRIPT first and the players second. A blowout pays
the winning team's runner and defence plus the losing team's passing game; a
grind pays both defences and whoever kicks. Six good players is not a lineup.
And when a model's number has been wrong ten times in the same direction,
distrust the number — that is not the same as avoiding the player.

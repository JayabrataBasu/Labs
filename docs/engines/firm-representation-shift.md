# Representation shifting (Gavetti & Levinthal 2000, Figs 9 and 10)

Mechanism `cognition.representation_shift` v1, `python/evolab/engines/firm/mechanisms/representation_shift.py`. Research question: does changing *which* N1 decisions a firm attends to, without any experience, raise its performance on a correlated landscape, and does the same change destroy experiential gains when both run together? Extract with quotes: `docs/dossiers/specs/cognitive-group.md` A1.6 (mortality, not used here), A1.7, A2 R5 and R6, A3 items 7 and 8. Fig 11 (dynamic landscape) is **not built**: it needs `world.landscape_change`, built separately. `search.cognitive_experiential` and its pinned hashes are untouched (the new class subclasses it and reuses its cognitive choice and trial; no hook was added).

## 1. What the paper fixes and what is declared here

Fixed by the paper (quoted in the dossier): three arms (fixed; random shift with a fixed probability per period independent of performance, the new representation replacing one of the N1 dimensions by one of the N-N1 others; semi-intelligent: deterministic threshold on fitness relative to the maximally fit organisation, 25 percent below, adopting the cognition of one of the leading organisations, the top third); pure cognitive in Fig 9 (the other N-N1 bits "are left fixed"), joint in Fig 10 "in the same manner"; N = 10, K = 3, N1 = 3, 3 x 30 organisations, clones in position and N1 set; 50 periods on the axes.

Declared (the paper does not say; each is a parameter or tested; the list is also the module docstring):

| # | Open choice | Declared value | Where it can be varied |
|---|---|---|---|
| 1 | random-shift probability | `shift_ppm`; swept 0.01, 0.03, 0.1, 0.3, 1 per period | experiments fig9, fig10 |
| 2 | horizon | 50 ticks (the figures' axis) | `ticks` |
| 3 | timing | tick 1 = cognitive choice for all firms; from tick 2 the shift decision reads the start-of-pass snapshot (fitness, Fmax, leaders, representations), so firm order cannot matter (tested); a shifting firm makes no trial that tick; no mortality in this rule | tests |
| 4 | fitness scale | integer sum of contributions, no rescaling; "25 percent below" = (Fmax - F) * 1e6 > `threshold_ppm` * Fmax, strict | boundary tests |
| 5 | "top third" | c = ceil(F * `leading_ppm` / 1e6) (90 firms, 333333: 30); leaders = all firms with fitness >= the c-th highest value (by value, so ties at the cut all count; rank with an index tie-break would make the fixed group the leaders because cloned starts tie) | `leading_ppm`; boundary tests |
| 6 | "overall population" of the semi-intelligent rule | all 90 firms (fn 9 "top 10 instead of top 30" fits 90; an inference) | mode `mixed` |
| 7 | adopted representation | the whole set of one leader chosen uniformly (may be itself); unchanged set = no shift, no re-optimisation | tests |
| 8 | after a shift | immediate re-optimisation over the new representation, other bits kept, unconditional; trial memory cleared | tests |
| 9 | experiential set in Fig 10 | decisions outside the *current* representation (`constrained` = 1, the joint arm of Fig 6/7); 0 = all N | `constrained` |
| 10 | start | clones of group 1 in form and representation, random N1-subset (keyed partial Fisher-Yates) | `clones` |

Draws: one keyed Philox draw per decision, own stream; tick 0 indices 0..N1-1 the start representation; at a shift decision 64 coin, 65 dropped decision, 66 added decision, 67 leader; trials index 0 (tested disjoint).

## 2. Exploratory results (not registered; no inference)

Specs `experiments/firm-representation-shift-fig9-explore.toml`, `-fig10-explore.toml`, `-sensitivity-explore.toml`; base `configs/firm-representation-shift.toml`. 100 runs per cell (seeds 1..100, one landscape per run, 90 firms, 50 ticks); reproduce with `PYTHONPATH=python python3 -m evolab run <spec> --out <dir> --jobs 4 --exploratory`, then per run `series.csv` columns `{fixed,random,semi_intelligent}_fitness_total / (30 * 10 * 65536)`. Values are group means over runs (0.5 is the random level; period 0 is 0.494). Differences are paired by seed, with standard error and the number of runs above / below.

**Fig 9, pure cognitive (paper: fixed ~0.54 flat; random rises to ~0.587 at period 50, still creeping; semi-intelligent ~0.615-0.62 from about period 10; printed SD/mean 0.153, 0.134, 0.117).**

| shift_ppm | tick | fixed | random | semi | random - fixed | semi - fixed |
|---|---|---|---|---|---|---|
| 100000 | 10 | .536 | .549 | .608 | +.013 (.001) 88/12 | +.073 (.003) 100/0 |
| 100000 | 20 | .536 | .558 | .614 | +.023 (.002) 95/5 | +.078 (.003) 100/0 |
| 100000 | 50 | .536 | .587 | .621 | +.051 (.002) 100/0 | +.086 (.003) 100/0 |
| 10000 | 50 | .536 | .541 | .608 | +.006 (.001) 77/23 | +.072 (.003) 100/0 |
| 30000 | 50 | .536 | .554 | .612 | +.019 (.001) 90/10 | +.076 (.003) 100/0 |
| 300000 | 50 | .536 | .623 | .625 | +.087 (.004) 100/0 | +.090 (.003) 100/0 |
| 1000000 | 50 | .536 | .635 | .627 | +.099 (.004) 100/0 | +.091 (.003) 100/0 |

Agreement: fixed flat at 0.536 (paper ~0.54); semi-intelligent ~0.61 by tick 10 and ~0.62 at 50 (paper ~0.615-0.62); ordering semi > random > fixed at every shift_ppm <= 0.3; random still rising at tick 50. At `shift_ppm` = 0.1 the random arm is .587 at tick 50, equal to the paper's ~.587; that is one of five values swept and the paper's probability is unknown, so it is not evidence the paper used 0.1. Disagreement / what changes with the undeclared probability: at shift every period the random arm (.635) overtakes the semi-intelligent one (.627), which the paper's ordering does not show; the random arm's level at tick 50 runs from .541 to .635 over the sweep, so "random is worse than semi-intelligent" holds only for shift probabilities below about 0.3 here. SD/mean not compared (the paper does not say what it is taken over).

**Fig 10, joint (paper: fixed ~0.545 at period 1 rising to ~0.71 by about 30; random and semi-intelligent both ~0.60-0.61 from about period 10, flat; fixed ahead by ~0.10; semi slightly above random in periods 3-8).**

| shift_ppm | tick | fixed | random | semi | random - fixed | semi - fixed |
|---|---|---|---|---|---|---|
| 100000 | 10 | .678 | .666 | .691 | -.012 (.001) 18/82 | +.013 (.002) 81/19 |
| 100000 | 50 | .706 | .698 | .716 | -.008 (.002) 31/69 | +.011 (.001) 84/16 |
| 300000 | 50 | .706 | .680 | .716 | -.026 (.002) 12/88 | +.010 (.001) 84/16 |
| 1000000 | 10 | .678 | .609 | .693 | -.069 (.002) 0/100 | +.015 (.002) 84/16 |
| 1000000 | 50 | .706 | .635 | .715 | -.071 (.003) 2/98 | +.010 (.001) 80/20 |

Agreement: the fixed arm reaches ~0.706 by tick 30 (paper ~0.71); a randomly shifting representation costs performance relative to fixed, more the more often it shifts (-.001 at shift_ppm = 0.01, -.071 at 1); with a shift every period the random arm sits at .61 at tick 10 (paper ~0.60-0.61). Disagreement, **plainly: the paper's central Fig 10 claim that the semi-intelligent arm is also far below fixed (~0.60) is not reproduced.** Here the semi-intelligent arm is *above* fixed by +.010 (.001) at tick 50 (80 runs of 100) at every shift_ppm (the semi arm does not depend on it), and the random arm is nowhere as flat and low as the paper's unless it shifts every period (still rising from .609 to .635 between ticks 10 and 50, not flat). The paper's "fixed ahead by about 0.10" is matched only by the random arm at shift_ppm = 1, and the gap here is .071.

**Sensitivity of the semi-intelligent arm (footnote 9; `shift_ppm` = 0.1; semi - fixed at tick 50, pure cognitive / joint):**

| threshold (shift if below) | leading | pure | joint |
|---|---|---|---|
| 25% below max (base) | top third (30) | +.086 (.003) | +.011 (.001) |
| 25% | top 10 | +.087 (.003) | +.012 (.001) |
| 10% | top third | +.169 (.004) | +.026 (.003) |
| 15% | top third | +.141 (.004) | +.025 (.002) |
| 50% | top third | +.005 (.001) | -.001 (.001) |
| 50% | top 10 | +.005 (.001) | -.001 (.001) |

Agreement: top 10 instead of top 30 has a negligible effect (paper fn 9). Disagreement: a threshold of 50 percent *below* the maximum removes the advantage in the pure cognitive condition (semi .541 vs fixed .536 at tick 50; almost no firm is ever that far below), and a shift trigger at 10-15 percent raises it a lot (.705, .677 vs .621). The paper says thresholds of 50 or 85 percent "have negligible impact" (numbers not shown); under either reading of those numbers (50 or 85 percent of the maximum as the boundary) the impact here is not negligible. What the paper's "50 or 85 percent" means is ambiguous, so this may be a difference of reading, not a result.

## 3. What the results do and do not show

They show that this implementation of the paper's rules, with the declared choices, reproduces the Fig 9 ordering and approximate levels and the Fig 10 cost of frequent random shifting, and **does not** reproduce the Fig 10 cost of semi-intelligent shifting. Candidate reasons for the Fig 10 miss, none tested: the paper's fitness scale or threshold differ (its fitness is on a 0..1 scale; ours an integer sum, ratios are the same); its shifting firms may lose more than their N1 bits (e.g. reset their experiential history or their position); the semi-intelligent firms may shift far more often than here (ours: 23 percent of the group at tick 2, 3 percent at tick 50); the order of events in a period. Nothing here is about real organisations: the result is that a specified mechanism on a specified NK landscape generated these curves. Single landscape family, N = 10, K = 3, N1 = 3 only.

## 4. Tests and faults

`python/tests/test_firm_representation_shift.py` (31 tests): trajectory, representation and shift-counter equality with an independent reference (plain lists and dictionaries, Fractions for the threshold and the top-third count) on 11 configs x 40 ticks covering all modes, experiential 0/1, constrained 0/1, clones, shift probabilities 0.01..1, thresholds 0.05..0.4, leading 0.2..0.5, firms 7..90-scale, N 8..10; exact boundaries (749,999 vs 750,000 of 1,000,000; the same against an odd maximum; ppm 0 and 1,000,000; the ceiling count for 9 population/ppm pairs; ties at the cut; dead firms; an unchanged adopted representation; the coin at value and value + 1); properties (representation size stays N1; fixed / probability 0 / threshold 1e6 never shift; a random shift swaps exactly one decision for an outside one; shift re-optimises and keeps the other bits; pure cognitive forms change only on shift; fixed group flat; firm-order independence under shuffled and reversed order; determinism; state hash sees representation, counters, modes; constrained trials never touch the current representation; trial memory cleared; distinct draw indices; coin independent of performance; snapshot recomputed each pass); design (groups and clones, period 1 equals the existing rule's cognitive choice, series columns add up, bad configs refused, existing rule untouched); directions (Fig 9 ordering at shift 0.1; Fig 10 fixed above random at shift 1).

Deliberate faults: 47 single-line mutations of `representation_shift.py` (threshold `>=`, +/-1 ppm, off-by-one in the cut, floor instead of ceiling, strict leaders, rank tie-break, draw-index collisions, coin inverted or `<=`, drop from outside, stale or live snapshot, no reset of memory, no re-optimisation, shift plus trial, experiential ignored, shift at tick 1, fixed shifting, semi never, wrong counter, mode order, clone source and copy, state hash missing counters or modes, dead firms counted, wrong column group, random choice, `constrained` ignored, five validation loosenings). First pass 46 of 47 caught; the survivor (dead firms counted in the snapshot) was a test gap, now pinned by `test_dead_firms_are_neither_the_maximum_nor_leaders_nor_counted`; second pass 47 of 47 caught. Mutation runs used the four fast test classes, not the direction tests.

## 5. Unverified
- The paper's own SD/mean ratios and the exact curve values were read from the extract (eye readings), not from data.
- Interaction with the selection rules (`copy_firm` is implemented and tested in isolation; a run with mortality was not made).
- Which leaders the paper's semi-intelligent firms can see (all three groups, fn 9 inference) was not varied (one group only).
- Fig 11 not built.

## Figure 11: shifting on a dynamic landscape (added 2027-01-02, by me, not by the build agent)
`configs/firm-shift-dynamic.toml` + `experiments/firm-representation-shift-fig11-explore.toml`: the Figs 9/10 world with `world.landscape_change` (8 of 10 contributions redrawn at ticks 5, 10, 15 ..., random each time) listed first. 100 seeds, 48 ticks, exploratory, not registered. "Relative fitness" is undefined in the paper; I take group fitness divided by the fixed group's fitness (an inference; the extract reads the paper's values as about 0.98-1.04).

Joint condition (experiential = 1), shift_ppm = 100000 (a placeholder, see above):

| tick | 5 | 6 | 10 | 16 | 25 | 35 | 48 |
|---|---|---|---|---|---|---|---|
| random / fixed | 0.999 | 1.000 | 0.996 | 1.008 | 1.019 | 1.019 | 1.085 |
| semi-intelligent / fixed | 1.025 | 1.032 | 1.028 | 1.052 | 1.055 | 1.059 | 1.146 |

- Agrees in direction with the paper's statement that informed shifts help after a change while random shifts do not: semi-intelligent is 1.03 soon after the first change, random about 1.0. The early value matches the paper's reading (about 1.03-1.04).
- Does not reproduce "the two converge": the semi-intelligent ratio keeps rising (1.146 at tick 48), and the random ratio drifts above 1 late. That explanation was later TESTED (`docs/engines/mismatch-investigation.md`): with the fixed group allowed to search all decisions (`constrained = 0`) the phase-matched ratio drifts much less (semi-intelligent 1.037 to 1.071, random .988 to 1.022 between ticks 8 and 48), so the drift was reduced by about two thirds (semi/fixed ratio change +.114 to +.034 at the same phase of the change cycle) but not eliminated by freeing the fixed group. Pure cognitive runs show larger ratios (semi about 1.10-1.22), and random shifts at shift_ppm 0.3 are above 1 throughout.
- Not compared: the spike-and-decay pattern after each change, which this aggregate does not show; the random-shift probability is unknown.

## Fix found while combining this with the landscape change
The cognitive and shifting rules cached the landscape's fitness table once at start-up, so after a landscape change they would have searched a stale landscape. The landscape-change agent's own dynamic config combined exactly these rules. Fixed: the engine counts changes (`landscape_epoch`), and `values` is re-read when the count changes (test: `RulesFollowTheLandscapeAfterAChange`, seen to fail first). Earlier results that used both together: none were reported.

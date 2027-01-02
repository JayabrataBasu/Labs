# Firm engine: timed landscape change, noisy search, incumbent cohort

Three new rule modules in `python/evolab/engines/firm/mechanisms/` (loaded by the plug-in loader): `landscape_change.py` (`world.landscape_change`, `measure.incumbent_cohort`) and `noisy_search.py` (`search.noisy_local`, `search.noisy_long_jump`). Sources: Levinthal 1997 s4 and s5.1 (Figs 6, 7, 9), Gavetti & Levinthal 2000 (A1.8); extracts in `docs/dossiers/specs/levinthal-arend-group.md` (A7, A8, A10) and `cognitive-group.md` (A1.8). Every choice the papers leave open is in the module docstrings and below.

## Design
- **An intervention is configuration.** `world.landscape_change` is a rule in the config (params `at_tick`, `repeat_every`, `count` XOR `explicit`, `choice`), so the schedule is in the config hash, and `manifest.json` carries `interventions`: the declared schedule and the events that happened (tick, change number, decisions). A run without an intervention rule has no such key.
- **What a change does.** At `begin_tick` of a scheduled tick it redraws the whole contribution table of each chosen decision from new Philox keys (world stream 0, tick tag `1000 + 2c` for a common function, `1001 + 2c` for a firm's private one, `c` the change number). Other decisions' tables, interaction sets and all earlier draws are untouched. Fitness stays an integer sum; the bounds cache of every landscape object is invalidated and `engine.global_fitness` (if enumerated) is recomputed.
- **All firms.** One common landscape (`shared = n`): one table, every firm changes. Per-firm landscapes: a chosen shared decision gets the same new common table everywhere; a chosen private decision gets a new private table per firm.
- **Order.** List the change rule first: survival of the change tick then sees the new landscape (Levinthal: incumbents of period 24, change in period 25). Listed after the selection rule it acts one period later.
- **Which decisions.** `explicit` (a list) or `count` decisions by keyed partial Fisher-Yates on this rule's stream, keyed by the tick (`choice = "each_time"`; `"once"` reuses the first change's choice). G&L do not say whether the eight are fixed or random each time. Levinthal Fig 6: `explicit = [0]` ("the first element"). Fig 7: five decisions, **which five is not given**; declared: `count = 5`, random each time.
- **Engine core edits (exact):** `engine.py` `run()` adds `manifest["interventions"]` from any rule with `manifest_record()` (only when non-empty); `world.py` adds `TICK_CHANGE` and `Landscape.redraw`. Nothing else in the core.

## Noise (Levinthal s5.1), declared
The paper: perceived fitness of a possible form = true fitness + uniform error on [-E, E], E = Delta x epsilon, Delta = attributes differing from the current form; epsilon = 0.025 "relatively noisy". **Not given** (A8): whether the current form is also perceived with noise; whether local moves use Delta = 1; independence of draws; the fitness scale (our fitness is a sum of N integers 0..65535). Declared: E = floor(Delta x noise_ppm x N x 65536 / 10^6) (0.025 at N = 10 is 16384 per differing attribute); the current form at its true fitness (`reference = "true"`); each evaluation its own keyed draw; adopt iff perceived strictly greater; local search keeps Levinthal's first-superior order; survival uses true fitness. **Alternative arm, `reference = "noisy"`**: the current form also gets an independent error of half-width E(Delta = 1). Zero noise is tested identical to `search.local` / `search.long_jump`.

## Cohort measure
`measure.incumbent_cohort(at_tick = 24)`: at the end of period 24 every slot's firm is an incumbent; firms that selection kills leave the cohort; a newborn in the slot is not an incumbent. Columns: `cohort_alive`, `cohort_alive_jumped`, `cohort_dead`, `cohort_dead_jumped` (cumulative, end of tick). Fig 6 = `cohort_alive / 100`. Fig 7 = (`alive_jumped / alive`) / (`dead_jumped / dead`), where "jump" = an **accepted** long jump from period 25 on (every firm tries every period, so attempts cannot separate anyone). Selection is `selection.survival_birth` with the declared survival formula (`linear` P = F/Fmax is a reading; `squared` is the sensitivity arm; computed genetic load). Order per period: change, survival, local search, long jump, births.

## Tests (`python/tests/test_firm_landscape_change.py`, 32 tests)
Independent stepper (tuples, explicit agent identities so the cohort is followed by identity, thresholds on the 32-bit word) equals the engine's forms, cohort counts and schedule on nine configs over 30 ticks; schedule ticks and decision sets against a reference; exact new table values and the fitness of all 256 forms against an independently written landscape before and after; fitness change of every form equals the sum of the changed contributions; no change before the tick (trajectory equals a world without the rule); bounds and global fitness follow the change; per-firm landscapes (shared, private) against `PrivateReference`; determinism and firm-order independence; every draw key distinct; noise half-width and error at the boundary words; ties are not improvements; survival uses true fitness; manifest record; 15 refusals; pinned state hashes; G&L eight-of-ten every five periods.

## Deliberate faults
28 faults applied to the code, the test files run, then reverted (`/tmp` harness, not kept): wrong change-tag, bounds not invalidated, schedule offset, change-number off by one, Fisher-Yates without `+j`, count+1, global fitness not refreshed, `each_time` acting as `once`, change in `end_tick`, only the first landscape redrawn, noise `>=`, jump error not scaled by distance, half-width rounded up, reference noise ignored (two), noise draw index reused, jump noise sharing the candidate's draw, cohort (dead not removed; dead-jumped not counted; jumped not cleared at death; cohort formed a tick late; jump counted at the formation tick; non-members counted; jump recorded on attempt; jumped set not reset each tick), manifest without events, unsorted explicit, private tag = common tag. 27 were caught at once; **`>=` in noisy local search survived** the first test set (tie-free samples) and is caught after `test_a_tie_in_perceived_fitness_is_not_an_improvement` was added. Redrawing an aliased landscape twice is an equivalent mutant (same keys) and was not tried.

## Exploratory results, not registered (100 runs per cell: seeds 1-100, each its own landscape and population; N = 10, 100 firms, 50 periods)
Configs `configs/firm-levinthal-change.toml`, `-change5.toml`; specs `experiments/firm-levinthal-fig{6,7,9}-explore.toml`; reader `scripts/levinthal_change_report.py`. Paper values are read off the figures by eye (`[fig-read]`, approximate). Mean % of the 100 incumbents alive, +- standard error of the mean.

**Fig 6** (one decision changed, no noise), period 50:

| K | paper (approx.) | engine, linear survival | engine, squared survival |
|---|---|---|---|
| 0 | 100 | 100.0 +- 0.0 | 100.0 +- 0.0 |
| 1 | about 78 | 80.6 +- 1.8 | 77.3 +- 2.5 |
| 5 | about 52 | 48.2 +- 1.9 | 46.6 +- 2.9 |

Agreement in direction and rough size. K = 0 stays at 100% because, by period 24, firms share the one peak and nobody's fitness is below Fmax; survival falls with K although the immediate change is K-independent. Period 25: 98.6 / 94.2 for K = 1 / 5 (linear).

**Fig 7** (five decisions changed, no noise; pooled ratio of accepted-long-jump frequency among survivors to non-survivors; the mean of per-run ratios is inflated by small denominators and is not used):

| K | paper (approx.) | linear, periods 26 / 30 / 40 / 49 | squared |
|---|---|---|---|
| 1 | 1.0 to 1.2 | 1.29 / 1.06 / 1.18 / 1.18 | 1.19 / 0.84 / 0.94 / 0.97 |
| 5 | about 1.4 rising to 1.9 | 2.08 / 1.65 / 1.81 / 1.72 | 1.76 / 1.51 / 1.59 / 1.55 |

Agreement: near 1 at K = 1, clearly above 1 (about 1.6 to 2.1) at K = 5. **Disagreement: no rise with time at K = 5** (the engine's ratio is highest in the first periods, then flat near 1.7 to 1.8); the value at period 49 (1.72) is close to the paper's 1.9 but the path is not the paper's. Survivor shares at period 50 in this setting: 62.5% (K=1), 21.9% (K=5) (linear).

**Fig 9** (one decision changed, epsilon = 0.025), period 50, linear survival:

| K | paper (approx.) | current form true | current form also noisy |
|---|---|---|---|
| 0 | about 70 | 55.6 +- 2.0 | 47.4 +- 1.7 |
| 1 | about 70 (same as K=0) | 64.6 +- 2.0 | 54.7 +- 1.8 |
| 5 | about 50 | 43.3 +- 1.8 | 41.8 +- 1.7 |

(squared survival: K=0 37.0 / K=1 50.4 / K=5 38.9 with the true reference; 27.6 / 37.3 / 36.8 with the noisy one.) Agreement: K = 0 is no longer 100% under noise; K = 5 is below K = 1. **Disagreement: K = 0 and K = 1 are NOT indistinguishable here** (K = 0 lower than K = 1 by about 9 points, 3 standard errors, true-reference arm; about 7 with the noisy reference); K = 5 lies closer to K = 0 than the paper's K = 5 lies to its K = 0/1 pair, and with the noisy reference K = 0 drops to the level of K = 5 (47 vs 42). Levels are below the paper's at every K. Check on the noise scale: local-move rate per firm-period over periods 15 to 24 (true reference) is 0.79 (K=0), 0.49 (K=1), 0.13 (K=5); the paper says "some eighty percent" of the population at latter stages without saying for which K, so K = 0 matches and the others are below. Nothing was tuned to the paper.

What this shows and does not: the declared mechanisms (first-superior local search, strict-superior long jumps, survival F/Fmax, additive integer noise, cohort by identity) reproduce the **directions** of Figs 6 and 7 and the K = 5 and "not robust" parts of Fig 9, and not the K = 0 = K = 1 overlap. Because the paper's survival formula, Fig 7 respecification, noise scale details and order of events are not fixed, a difference in Fig 9 cannot be laid on the noise alone. The squared and noisy-reference arms move levels by up to 20 points; K = 5 stays below K = 1 in all four arms, but K = 0 is below K = 1 in all four as well, and with squared survival K = 0 (37.0) is not above K = 5 (38.9).

## Not built / unverified
- Fig 11 of Gavetti & Levinthal (shifting representations, relative fitness): only the eight-of-ten-every-five-periods landscape rule exists (`configs/firm-dynamic-landscape.toml`, schedule and determinism tested); no experiment was run on it.
- The paper's survival formula, which five dimensions, the noise for a noisy current form and epsilon = 0.01 are unknown; only the declared sensitivity arms above were run.
- No statistical test of K = 0 against K = 1 beyond the standard errors quoted; 100 runs per cell is the paper's number, not a power calculation.

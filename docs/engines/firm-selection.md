# Firm engine: selection (`selection.*`)

Two mechanisms from the literature and one null model, in `python/evolab/engines/firm/mechanisms/selection.py` (loaded by the plug-in loader at the end of `rules.py`). Sources: `docs/dossiers/specs/levinthal-arend-group.md` (Levinthal 1997, s2.2) and `cognitive-group.md` (Gavetti & Levinthal 2000, A1.6). Every choice the papers leave open is in the module docstring (numbered 1-11) and repeated here.

| id | source | what it does |
|---|---|---|
| `selection.mortality_replacement` | Gavetti & Levinthal 2000, p.126-127 | each tick each firm dies with probability 1 - F/Fmax (Fmax = current population maximum); dead firms become copies of a uniformly random survivor |
| `selection.survival_birth` | Levinthal 1997, s2.2 | survival (start of tick) by a declared formula of F/Fmax, then the search rules, then births (end of tick): random form with probability = genetic load, otherwise a copy of a survivor drawn with probability proportional to fitness |
| `selection.neutral_replacement` | none: a null model | death probability `death_ppm` independent of fitness; same replacement. Separates drift from selection |

## Engine change (minimal, `engine.py`)
The engine applies rules per firm, but selection acts on the population. Three small additions, none of which changes a run without a selection rule (the earlier firm tests pass, pinned hash unchanged):
1. `Engine.alive` (all True at tick boundaries). `step` skips dead firms for every rule. It is False only between a death and its birth inside one tick (Levinthal footnote 11: non-survivors cannot jump).
2. Optional rule hooks `begin_tick(engine, tick)` and `end_tick(engine, tick)`, called before and after the rule pass. Levinthal's order survival, search, births needs both around the listed search rules.
3. `step(order=None)`: visiting order of firms, only so that tests can show the result does not depend on it.
Also in `rules.py` (not avoidable: Fig 8 needs a replica to carry its search mode): `CognitiveExperiential` now keeps a per-firm `joint` flag (was `firm < joint_firms`), copies `rep/tried/done_cognition/joint` in `copy_firm`, and reports `joint_firms` as the current count (equal to before without selection); `Aspiration` gained `copy_firm` and `reset_firm`.

## How a population step is made safe under a per-firm engine
- Mortality: done once per tick from `apply` at firm 0, a no-op for every other firm. It reads the forms at that moment, decides all deaths from that one snapshot, and writes only dead slots from surviving sources, so no firm's fate depends on a write already made. Position in the tick is the listed position of the rule.
- Survival/birth: survival in `begin_tick`, births in `end_tick`; `apply` does nothing.
- Draws are keyed `(seed, stream, tick, firm, index)` with distinct indices (mortality: 0 death, 1 parent; survival/birth: 0 survival, 1 birth kind, 2 random form, 3 parent); a test records every call and requires no triple twice.
Tested: visiting firms in reverse and in a random order gives the same state hash for six configs (including with aspiration).

## Declared choices (what the papers do not fix)
1. **Survival formula of Levinthal 1997: not given in the paper.** `survival` = `linear` (P = F/Fmax), `squared` (P = (F/Fmax)^2) or `threshold` (survive iff 2F >= Fmax). They are a sensitivity set; none is "Levinthal's". Mortality uses G&L's formula only.
2. **Fmax** = maximum over all living firms at the moment of the decision (not the landscape maximum). For G&L, whose within-period order is not given, the position of the rule in the list fixes it (after the search rule: after this period's search).
3. **Integers.** Deaths: `below(word, Fmax) < Fmax - F`, exact probability ceil(m 2^32 / n) / 2^32, within 2^-32 of m/n. Genetic load: ppm, floor(10^6 (S Fmax - sum F) / (S Fmax)) over the S survivors, 0 if S Fmax = 0. Fitness is a sum of integer contributions, never divided.
4. **Ties / degenerate cases.** Firms at Fmax have death probability 0; equal fitness means nobody dies; Fmax = 0 means nobody dies; the Fmax firm always survives, so the survivor set is never empty and a population of one never dies. Empty populations cannot arise (the engine refuses firms < 1).
5. **Slot semantics.** A replacement fills the dead firm's slot; the slot keeps its index and so its own landscape when landscapes are per firm (`world.shared < n`); the copied form is evaluated on the slot's landscape (tested against the private reference). Full replica: also representation, search mode and trial memory (cognitive), aspiration level, pending imitation. G&L do not say whether the replica copies type and representation; it must copy type for Fig 8's proportion to move.
6. **Genetic load** (Levinthal): `load_source = "computed"` = 1 - mean/max over the survivors after search, at the time of births; `"fixed"` = `genetic_load_ppm`. `genetic_load_ppm` is required even when ignored (no silent defaults). Random birth = uniform random form; replication copies the form exactly (the paper mentions no copying error).
7. **Parent choice:** proportional to fitness among survivors at birth time by `below(word, sum F)` over the cumulative sum in index order; if the survivors' total fitness is 0, uniform.
8. **Random births with a rule that cannot initialise a newborn** (the cognitive rule: no defined representation) are refused at start-up; copy births are always possible.
9. **Known small interaction:** a firm dead in transit is still in the reference sets some rules read (`engine.before`, the aspiration rule's mean of others). Stated, not corrected.
10. One selection rule per world.
11. **Neutral null:** if every firm would die in one tick, nobody dies that tick.

## Consequence of integer fitness worth knowing
Fitness is a sum of 8-10 contributions uniform on 0..65535, so F/Fmax is close to 1 for almost all firms: selection is weak. With 90 firms in the Fig-8 world the mean death rate is 0.0515 per firm per tick (51494 ppm, mean over seeds 1-40, 50 ticks). The `threshold` formula almost never kills on these landscapes (it needs F < Fmax/2), which is why it is tested with controlled fitness values and excluded from the "some death occurs" check.

## Tests (`python/tests/test_firm_selection.py`, 45 tests)
- **Independent stepper** (tuples, `Fraction`, thresholds on the 32-bit word instead of the engine's floor form): engine forms and the list of dead firms per tick agree for ten configs (both mechanisms, all formulas, fixed and computed load, search before and after selection, 40 ticks); the pinned hashes are confirmed by it.
- **Exact known answers** by boundary words (the draw is mocked so that the word just below and just at the cutoff are used): death at F/Fmax of 1/2, 1/3, 2/3, 7/10, 3/65535, 100/101; Fmax firm survives on every word; threshold exactly at half; squared and linear survival cutoffs; the fitness-proportional parent at every cumulative boundary (fitness 1,2,5); birth kind exactly at the load cutoff; genetic load values 1/2, 333333 ppm and 0; uniform survivor pick at thirds. Frequency checks at 5 sigma for 1 - F/Fmax, the birth kind and the parent shares.
- **Properties:** the fittest firm never dies (five seeds, five rules); population size constant; births = deaths each tick; zero load creates no new form; without search and random births the maximum never falls and the number of distinct forms never grows; full load gives only random births; population of one and a population of identical firms are left alone; dead firms do not act between death and birth (spy rule); distinct draw indices.
- **Other rules:** replica of a cognitive firm is a full copy of some survivor; the joint count can spread and is in the series; aspiration copied and reset; imitation flag copied; private landscapes; refusals (random births with cognitive, two selection rules, bad or missing parameters).
- **Sensitivity:** squared kills more than linear (deaths at tick 1 over 60 seeds), both within 5 sigma of their exact expectation sum(1 - (F/Fmax)^e); the threshold's deaths equal exactly the firms with 2F < Fmax; squared selection leaves fewer distinct forms after 15 ticks than linear (20 seeds).
- **Neutral null:** deaths equal an independent computation; frequency q(1-q) for a given firm (the all-die guard); firm order irrelevant.

## Deliberate faults (each applied to the code, the test file run, then reverted)
23 faults tried: death probability F/Fmax instead of 1 - F/Fmax; `x <= top`; replacement reusing the death draw index; mortality run once per firm instead of once per tick; threshold `>` instead of `>=`; squared behaving as linear; cumulative boundary `<=`; uniform instead of fitness-proportional parent; load boundary `<=`; load over all firms instead of survivors; dead firms still acting (two ways: rule not marking them, engine ignoring the flag); parent weights including the dead; random form reusing the parent's draw index; newborn aspiration not reset; joint flag, representation and aspiration level not copied; births drawn from all firms including the dead; slot never revived; pending-imitation flag not copied. All caught, except two:
- "skip the `x == top` shortcut in survival" is an **equivalent mutant** (for x = Fmax, `below(word, Fmax^e) < Fmax^e` is always true), not a gap.
- the imitation-flag fault was **not caught at first**; `test_a_replica_copies_the_survivors_pending_imitation_flag_exactly` was added and catches it.
(The fault run was made on the suite before the neutral rule and that test were added; only the imitation fault was re-run afterwards.)

## Exploratory check, not registered (`experiments/firm-selection-explore.toml`, `firm-selection-neutral-explore.toml`)
Direction reported by Gavetti & Levinthal (Fig 8): with cognitive and experiential search combined, the proportion of cognitive organizations rises under selection. Setting: N = 10, K = 3, N1 = 3, 45 joint + 45 experiential clones (start: exactly 45 of 90 joint), argmax choice, constrained, mortality after the search rule, 50 ticks, **40 runs (seeds 1-40) per cell**. Number of joint firms of 90 (mean, SD across seeds; runs above / below 45):

| ticks | mortality 1-F/Fmax, argmax choice (the paper's rule) | control: mortality, random choice in the representation | null: neutral death at the same mean rate |
|---|---|---|---|
| 5 | 50.1 (7.7; 31 / 9) | 42.1 (7.1; 13 / 25) | 46.1 (3.7; 24 / 13) |
| 10 | 51.4 (10.1; 29 / 9) | 39.5 (9.4; 12 / 28) | 46.1 (5.3; 22 / 15) |
| 20 | 53.9 (13.9; 32 / 8) | 35.2 (12.2; 11 / 28) | 46.4 (7.1; 22 / 16) |
| 50 | 53.1 (19.0; 26 / 12) | 30.9 (17.5; 9 / 30) | 49.4 (10.6; 27 / 11) |

What this shows and what it does not:
- With the paper's rule the mean number of joint firms is above 45 at every recorded tick (53.1 of 90 at tick 50), and 26 of 40 runs end above 45 but 12 end below: a tendency, not a regularity; the across-run SD (19) is larger than drift alone gives (10.6).
- The neutral null over the same 40 seeds has mean 49.4, 2.6 standard errors above 45 in this small sample, which is not expected for a martingale (the count of a type under fitness-independent death and uniform copying has expectation 45 exactly). A separate check of the null over **400 other seeds (1001-1400)** gives a mean of 45.8 (SE 0.53, SD 10.5), consistent with no bias, so the 49.4 is taken as sampling noise; this 400-run check is not saved as an experiment spec. The 40-seed contrast (53.1 vs 49.4) is therefore weaker than it looks: it is within noise of 40 runs, and I make no inferential claim. Against the 400-run null mean, 53.1 (SE 3.0) is about 2.4 SE higher.
- The random-choice control moves the other way (30.9 of 90): when the cognitive choice is worthless, joint firms lose their first tick to it (no experiential trial in tick 1) and are selected against. So the rise with the paper's rule depends on the computation being worth its tick, as in the paper's free-argmax setting; this is a property of the declared rules, not a finding about firms. No budget-matched arm exists (see firm.md).
- Under the neutral null the two choice arms have identical type trajectories (the type count never reads a form): a consistency check, not a result.
- Only the direction is addressed. The size, the period-by-period curve, and Fig 8's survival-rate measure (which needs the cohort definition the paper does not fully give) are not compared. The 40 runs per cell is small; the paper reports 100-run averages.
- This is a statement about the specified mechanism and stochastic process, not about real organizations.

## Not built / unverified
- The G&L random-shift and semi-intelligent-shift representation arms (Fig 9), dynamic landscapes, Levinthal's noise and landscape-change survival figures (Fig 6, 7, 9).
- Levinthal 1997's own survival curves are not reproduced and the formula is unknown; `linear` is a reading, not a replication.
- Two tests in other files (`test_observed_runs_...` in `test_evolab.py`, `test_every_measure_...` in `test_organization.py`) need the Rust binary `target/release/lab`, absent in this worktree; they fail here independently of selection.

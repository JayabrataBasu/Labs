# Firm engine v0 (DR-031)

Firms are strings of N binary decisions on an NK landscape. Mechanisms are rules listed in the config and applied in order to each firm, every tick. Everything in firm state is an integer. Source: `python/evolab/engines/firm/`. Config: `configs/firm-nk.toml`. Specification sources: `docs/dossiers/specs/` (every quote machine-checked against `literature/text/`, which is git-ignored).

## What a source fixes, and what we chose

| Item | Source says | Engine does |
|---|---|---|
| Landscape | N binary decisions; contribution of decision i depends on itself and K others; fitness is the **average** of N contributions; contributions uniform on [0, 1], one per combination (Levinthal 1997 s2) | Contributions are integers uniform on 0..65535; fitness is the **sum** (compared, never divided). Ties are therefore real |
| Interaction set | K **successive** elements, circular (Levinthal s2, footnote 4); K random others "similar behaviour" | `neighbours = "successive"` (default use) or `"random"` (K distinct others per locus, keyed partial Fisher-Yates). Whether the two differ is an open question in the literature (`nk-landscape-search.md` s10) |
| Local search | Neighbourhood = one-decision variants; adopt "the first superior form that it discovers", not the steepest (Levinthal s2.1) | First improvement. **Declared:** examination order is a keyed random permutation redrawn each tick; "superior" = strictly greater; at most one move per tick |
| Long jump | Each period draw a new form, all N decisions anew at random; adopt if superior (s2.1) | Same, with `probability_ppm` (1000000 = every tick, the paper's baseline); strict improvement |
| Order within a period | "Local and distant search" (s2.3); which first is not given | Rules apply in the **listed order**: this is a parameter of the config, not hidden |
| Survival and births | Survival depends on fitness relative to the maximum; births copy or randomize by genetic load (s2.2); formula for survival **not given** | **Built** as `selection.*` mechanisms (`docs/engines/firm-selection.md`); survival formula is a declared choice with linear, squared and threshold variants. |
| Competition | None in Levinthal, Rivkin 2000, Csaszar-Siggelkow 2010 | None |

## Randomness
Counter-based Philox4x32-10 exactly as the Rust kernel (`crates/lab-rng`); both are tested against the three published Random123 vectors. World set-up uses stream 0 (tick 0: initial forms; tick 1: contribution tables; tick 2: random interaction sets); rule streams are 1..65535 and distinct. A firm's draws are keyed by firm id, so the order in which firms are visited does not change results (tested).

## Tests (all in `python/tests/test_firm_engine.py`)
- RNG known answers; draw layout equals the kernel's; out-of-range keys refused.
- Every one of the 2^N forms has the fitness given by an **independently written reference landscape**, for six (N, K, structure) settings.
- **Differential trajectories:** the engine's forms after 35 ticks equal an independently written stepper, for four configs; the pinned hash is confirmed by the reference.
- Known answers: K=0 has one peak and all firms reach it; without jumps every firm ends on a local optimum found by exhaustive search; fitness never falls and local moves change at most one decision; the expected number of distinct initial forms matches 1024(1-(1-1/1024)^100) = 95.32 (Levinthal reports 95.44, 95.57, 95.61, 0.6 to 1.4 standard errors above it); for K=N-1 the mean number of local optima is about 2^N/(N+1).
- Ties are not improvements (a flat landscape never moves). This test was added after a deliberate fault (`>=` instead of `>`) went unnoticed; all seven deliberate faults tried are now caught.
- Strict configs: unknown, missing, or out-of-range keys refused; no defaults.

## Imitation: `search.local_then_imitate` (Csaszar & Siggelkow 2010)
Best-improvement local search until stuck, then one imitation period copying `beta` practices exactly, unevaluated, from the best firm (`targeting` = discriminant: from the S shared decisions; nondiscriminant: from all N). Each firm has its own landscape with S shared contribution functions (`world.shared`; S = N is one common landscape). Declared where the paper is silent: template chosen from the forms at the start of the tick; "best" = performance scaled 0..1,000,000 between the landscape's worst and best form (integer, rounded down); ties to the lowest firm index; equal-best local alternatives to the lowest decision index; a shared function shares its interaction partners too. Tested against an independently written stepper (five configs), with eight deliberate faults, of which seven were caught at first and the eighth (template read after earlier firms moved) only after a targeted test was added.

Exploratory check, not registered (`experiments/firm-imitation-explore.toml`: N = 12, M = 5, S = N, nondiscriminant, 60 runs per cell; the paper averages 1,000): mean scaled performance at T = 4 / 10 / 100.

| K | beta | T=4 | T=10 | T=100 |
|---|---|---|---|---|
| 2 | 0 | 0.894 | 0.933 | 0.933 |
| 2 | 2 | 0.892 | 0.935 | 0.991 |
| 2 | 8 | 0.888 | 0.978 | 0.996 |
| 10 | 0 | 0.807 | 0.808 | 0.808 |
| 10 | 4 | 0.729 | 0.781 | 0.922 |
| 10 | 6 | 0.728 | 0.819 | 0.926 |
| 10 | 12 | 0.877 | 0.893 | 0.893 |

This has the direction the paper reports (K = 2: little effect of beta at T = 4, rising with beta at T = 10, a fast rise for beta of 1 to 2 in the long run; K = 10: intermediate beta worst at T = 4 and best at T = 100). I did not compare values with the paper's figures, and 60 runs per cell is a small sample.

## Cognitive and experiential search: `search.cognitive_experiential` (Gavetti & Levinthal 2000)
A firm's representation is N1 of its N decisions; a point of it is valued at the average fitness of the 2^(N-N1) forms consistent with it. "Joint" firms pick the best point once, at tick 1, keep their existing values for the other decisions, then search experientially (random untried decision, keep if strictly better, failures remembered, stuck when all have failed) over the unrepresented decisions (`constrained` = 1) or all N (0). Experiential firms search over all N from tick 1. `clones` = 1 makes the second half of the firms exact copies (form, representation) of the first half. Declared where the paper is silent: representation a uniformly random N1-subset; argmax ties to the lowest point; tick 1 is the cognitive choice only; trial order a keyed random draw. Two controls the paper lacks: `choice` = "random" (what the computation itself is worth) and `extra_first_trials` (tick-1 evaluations for experiential firms). Not modelled: survival and replacement (the paper's Fig 8), the dynamic landscape, representation shifting.

Tests: independent implementation agrees on six configs (30 ticks); best-point optimality checked against a separate landscape reference; K=0 closed form; constraint never violated; clones identical; flat-landscape ties; nine deliberate faults tried: six caught at once, weak acceptance and the argmax tie direction only after a flat-landscape tie test was added, and one (extra trials also for joint firms) is not caught: it changes nothing because joint firms spend tick 1 on the cognitive choice.

Exploratory, not registered (`experiments/firm-cognitive-explore.toml`; N=10, K=3, N1=3, 45 + 45 clones, 40 runs per cell; the paper averages 100). Mean performance (fitness / 1) of joint J and experiential E firms:

| constrained | choice | tick-1 trials for E | T=5 J / E | T=10 J / E | T=50 J / E |
|---|---|---|---|---|---|
| yes | argmax | 0 | .632 / .608 | .676 / .653 | .700 / .701 |
| no | argmax | 0 | .621 / .608 | .666 / .653 | .707 / .701 |
| yes | random | 0 | .587 / .608 | .636 / .653 | .660 / .701 |
| yes | argmax | 1024 | .632 / .700 | .676 / .700 | .700 / .700 |

Reading, stated narrowly. (1) The joint firms lead early by about .02 and the lead is gone by T=50, the direction of the paper's Fig 6; its size is not compared. (2) Replacing the best point by a random one removes the lead and, when the choice is locked in, leaves the joint firms worse at T=50 (.660): the early lead comes from the computation, not from having a representation. (3) Experiential firms given enough tick-1 evaluations to reach a local peak are at .700 at T=5, above the joint firms at that time: the cognitive advantage here is an advantage in evaluations per period, as the paper's free argmax implies. The value 1024 is not a matched budget, it is an upper bound on what evaluations could buy; a matched-budget arm needs a price for the argmax, which the paper does not give. No survival is modelled, so the paper's survival effect is untested here.

## Aspiration-gated search: `search.aspiration` (Levinthal & March 1981; Greve 2003 ch. 3 and 5)
Sources fix the shape, not the numbers. Historical aspiration is the exponentially weighted average L = A*L + (1-A)*P (Greve eq. 3.1, Levinthal & March's rule); social aspiration is the mean of the other firms' performance (Greve eq. 5.4, self excluded); they are mixed with weight `social_ppm`. A firm searches (one first-improvement local move) with probability `below_ppm` if P <= L (Greve counts P = L as below) and `above_ppm` otherwise: the step response of Greve's Fig 3.2a. His preferred kinked spline (Fig 3.2b) has no published coefficients, so it is not built. Levinthal & March's own search rule is a success/failure propensity model and is not built. Declared where the papers are silent: initial aspiration = initial performance; the step probabilities; the search act; performance = raw integer fitness; others' performance read at the start of the tick. Arithmetic is exact integers (L stored times 10^6, floored): the tests check it stays within 60e-6 of an exact `Fraction` recursion over 60 ticks and never passes P from below, which also holds for the exact recursion.

Tests: independent stepper with exact Fractions on five configs; certain search in both regions equals plain first-improvement search; no search moves nothing; above-aspiration firms do not search and ties count as below; memory 1 freezes L, memory 0 follows P; pure social level equals the others' mean; flat-landscape ties; eight deliberate faults (tie as above, response swapped, self in the social mean, memory weight swapped, social read after moves, rounding up, weak acceptance, zero initial aspiration), all caught (weak acceptance only after the flat-landscape test was added).

Exploratory, not registered (`experiments/firm-aspiration-explore.toml`; 50 firms, N=10, K=5, static landscape, memory 0.8, 40 runs per cell). Mean performance at tick 100, search attempts per run, firms at a local optimum:

| social weight | above-aspiration search | performance | attempts | at local optimum |
|---|---|---|---|---|
| 0 | 0 | .569 | 189 | 7.6 |
| 0 | 0.1 | .691 | 665 | 49.4 |
| 0 | 1 (always search) | .691 | 5000 | 50.0 |
| 0.5 | 0 | .687 | 1759 | 41.5 |
| 1 | 0 | .684 | 1968 | 41.7 |

Reading, narrowly. On a static landscape a firm with only historical aspiration stops as soon as its first move succeeds, because L trails P from below and never overtakes it (satisficing). That is a consequence of the declared rule, not a finding about firms. Social aspiration keeps below-average firms searching, so most of the performance is recovered with about 35-40% of the attempts of always searching; this is also close to by construction (roughly half the firms are below the mean at any time). The paper-level claims (search rises below aspiration, the kink, the response to slack) are not tested, since there are no shocks, no slack and no competition in this world.

## Later additions and corrections (2027-01-02)
- More mechanisms, each with its own doc: survival and births (`docs/engines/firm-selection.md`), Rivkin error-model imitation and Lazer & Friedman network imitation (`docs/engines/firm-imitation.md`; its 31 quotes are machine-checked), and the separate `march` engine (`docs/engines/march.md`). The sensitivity study of declared choices is `docs/engines/firm-sensitivity.md`.
- The cognitive rule's state hash now includes per-firm search-mode flags (added for selection); forms are unchanged and five pinned `cog_*` hashes in `python/tests/test_firm_sensitivity.py` were re-pinned for that reason.
- From the sensitivity study (200 paired seeds, one agent's report, not re-run by me): the aspiration result above depends on the declared initial aspiration. With the best initial performance as start, purely historical aspiration reaches .661, not .571, and the social-minus-historical gap falls from .116 to .026; so "historical-only firms stop after their first success" is a consequence of that declared choice, not of the sources.
- Csaszar & Siggelkow: the paper says the recipient "will randomly select" the practices it copies, so the random subset is source-fixed. The study's alternative (lowest-indexed practices) removes the beta benefit at K=8, which shows the mechanism needs a diverse random choice; it is not a free parameter of our reading.
- Random versus successive neighbours, event order (jump first or local first), start-of-tick versus sequential template and all tie rules at 16-bit resolution made no detectable difference to the headline outputs.

- Also built: timed landscape change and noisy search (`docs/engines/firm-landscape-change.md`: Levinthal Figs 6, 7, 9; Fig 9 is only partly reproduced), representation shifting (`docs/engines/firm-representation-shift.md`: G&L Fig 9 reproduced, Fig 10 semi-intelligent arm NOT reproduced, Fig 11 direction only), March Figs 3 and 4 and Levinthal Fig 8 (`docs/engines/march-figures-3-4.md`, `docs/engines/levinthal-fig8.md`).

## What this version does not show
It reproduces the **qualitative** Levinthal pattern (single peak at K=0; more distinct forms at higher K; long jumps lift fitness) in an exploratory 10-seed run (`experiments/firm-levinthal-explore.toml`, not registered). It does not reproduce his published figure values; I have not compared curves. Survival, births, noise, and changing environments are not built.

## Next (each from the extracted specs, with open rules named)
Imitation (Lazer-Friedman copy-and-revert vs Csaszar-Siggelkow exact copy when stuck: two different mechanisms), cognitive search (Gavetti-Levinthal 2000 with a budget-matched control), the March 1991 model with Chanda-Miller's three program features, aspiration (Levinthal-March 1981 moving-average rule; Greve's spline response).

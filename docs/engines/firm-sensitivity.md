# Firm engine: sensitivity to declared choices

Status: exploratory, not registered. Every number below is printed by `scripts/sensitivity_firm.py report` from runs of the commands in "Reproduce"; the full printed tables are in the appendix. Nothing here says how real firms behave; it says how far the engine's outputs depend on choices the source papers leave open (`docs/engines/firm.md`).

## Method
- **Direct Engine use.** Alternatives that need code are scratch subclasses (`sens.local`, `sens.imitate`, `sens.cognitive`, `sens.aspiration`) in `scripts/sensitivity_firm.py`. Production rule classes are not edited. With every flag at its production value each variant reproduces the production state hash exactly (`python/tests/test_firm_sensitivity.py`, class `Equivalence`).
- **Existing parameters used where they exist:** `world.neighbours`, `search.long_jump.probability_ppm`, rule order in the config, aspiration `below_ppm` / `above_ppm`, cognitive `constrained` / `choice`, imitation `beta`. One extra scratch knob: the landscape's contribution resolution (`world.CONTRIBUTION_BITS`, production 16), lowered to 4 and 2 bits so that exact ties become common.
- **Seeds and pairing.** 200 seeds (101 to 300) per cell; every cell of a study uses the same seeds, so the seed fixes landscape, initial forms and rule streams. An effect is the mean over seeds of the per-seed difference. Exception: random vs successive neighbours builds different landscapes from the same seed, so only initial forms are shared.
- **Intervals.** Percentile bootstrap, 4000 resamples of seeds, 95%, `random.Random(12345)`. "DiD" is the difference in differences: the mean over seeds of (headline contrast under the alternative) minus (headline contrast under the production choice). Several hundred intervals are reported with no multiplicity correction, so a few excluding zero by a hair (lower or upper bound within 0.0005 of 0) are expected by chance; I do not read those as findings.
- **Outcomes.** Performance = mean fitness per firm / (N * max contribution), in 0..1 (scaled performance 0..1 for imitation, as in `firm.md`); distinct forms; firms at a local optimum (ties count as not better); search attempts where a rule counts them.
- **Headline contrast** per mechanism, the claim whose robustness is tested: long jumps lift performance (jump effect) and K raises distinct forms; imitation benefit (beta = 5 minus beta = 0); joint minus experiential performance (cognitive); social minus purely historical aspiration, and gated minus always-searching performance (aspiration).
- **Sizes.** N = 10 decisions, K from 2 to 8, at most 50 firms (5 for imitation, 40 for cognitive), horizons 50 to 100 ticks. Claims hold for these sizes only.
- Reading rule: a choice is "robust" when its effect on the outcome and the DiD on the headline contrast both have intervals around 0 or tiny next to the contrast (I call tiny < 10% of the contrast's own size); it "matters" when the DiD interval excludes 0 and the change is more than 10% of the contrast, or the sign changes.

## Result summary

### Robust to the choice
| Mechanism | Choice flipped | Evidence (200 paired seeds) |
|---|---|---|
| NK interaction structure | `successive` vs `random` neighbours, N=10, K = 2, 5, 8 | Jump effect on performance at T=50: DiD -0.0004 [-0.0032, +0.0022] (K=2), +0.0013 [-0.0011, +0.0038] (K=5), +0.0012 [-0.0006, +0.0030] (K=8). K=8 minus K=2 in distinct forms at T=50: +24.8 (successive), +25.2 (random), DiD +0.36 [-0.45, +1.16]. Performance differences between the two: all within 0.0052 of zero; all 6 K/arm intervals at T=50 include 0; at T=5 one of six excludes 0 (K=2, local: -0.0051 [-0.0097, -0.0004]). Detectable but small: random has fewer distinct forms at K=2 (-0.78 [-1.31, -0.21] of 8.4) and K=5 (-1.31 [-1.84, -0.80] of 22.8) |
| Local search | Ties accepted (`weak`), at the production 16-bit resolution | Performance identical to the strict rule in every cell (0.0000, intervals [0.0000, 0.0000]); distinct forms differ only at K=2, local arm: -0.01 [-0.01, 0.00], i.e. an exact tie occurred in a handful of the 200 runs |
| Local search | Examination order fixed ascending or descending instead of a redrawn random permutation | Final performance within 0.003 of random order (T=50: asc +0.003 [0.002, 0.004] at K=2, -0.000 [-0.002, 0.001] at K=5); jump effect DiD -0.0007 [-0.0013, -0.0001] at most (jump effect 0.0049) |
| Long jump | Rule order (jump before local vs local before jump) | Performance at T=50 differs by at most 0.0002 (all intervals include 0) for every p and K=2, 5 |
| Imitation | Template from start-of-tick forms vs current (sequential) forms | Beta effect DiD at T=100: +0.000 [0.000, 0.000] (K=2), +0.001 [-0.002, +0.003] (K=8); at T=10: +0.001 [0.000, 0.003] (K=2) and +0.007 [0.002, 0.012] (K=8, about 20% of that effect's 0.035: a small size change at T=10 only) |
| Imitation | Tie of best firm (lowest vs highest index), tie of equal-best local alternatives (lowest, highest, random), ranking by scaled vs raw fitness | Exactly 0 difference in every cell tested at 16 bits (imitate and res_imitate studies) (with one landscape, equal fitness means equal form, and no two local alternatives tie). At 4 bits within 0.001; at 2 bits beta-effect DiD -0.002 [-0.005, 0.000] (best ties), -0.004 [-0.008, 0.000] (local ties high), -0.000 [-0.004, 0.003] (random); `rank_raw` is 0 at every resolution |
| Cognitive search | Argmax tie to the lowest vs highest point | Identical in all 200 seeds, K=3 and 7 (DiD 0.000 [0.000, 0.000]); no tie arose |
| Cognitive search | Representation = random N1-subset vs first N1 decisions vs evenly spaced | J-E DiD at T=10 and T=50 all include 0 (largest: -0.003 [-0.006, +0.001]); only `first`, K=3, T=5 excludes 0 (+0.004 [0.000, +0.007]) |
| Aspiration | Others' performance read at start of tick vs current forms | Social-minus-historical effect on performance: DiD -0.0004 [-0.0013, +0.0005]; attempts +33 [+11, +55] of 1,553; optima -0.20 [-0.65, +0.23] |

### Change the size of an outcome by more than the sampling interval, sign unchanged
| Mechanism | Choice | What changes |
|---|---|---|
| Local search | One move per tick (production) vs climb until stuck each tick | Performance at T=1: +0.151 [+0.147, +0.156] (K=2), +0.123 [+0.120, +0.125] (K=5); T=5: +0.020 and +0.008; gone by T=10 (K=2: +0.000 [-0.001, +0.001]; K=5: -0.002 [-0.003, -0.001]). Speed only; the fixed point is the same |
| Local search | Random vs fixed examination order | T=5 performance -0.003 to -0.005 (all four intervals exclude 0) and 0.6 to 1.7 fewer distinct forms at T=50 (of 8.4 and 22.8): a fixed order funnels firms the same way |
| Long jump | `probability_ppm` (an existing parameter) | Jump effect at T=50, local first: K=2: +0.0215 (p=1), +0.0113 (0.3), +0.0049 (0.1), +0.0007 (0.01), +0.0001 (0.001); K=5: +0.0378, +0.0204, +0.0094, +0.0012, +0.0001. The sign is always positive, the size spans more than two orders of magnitude |
| Landscape | Random vs successive neighbours | Distinct forms at K=2 and K=5 differ by 0.6 to 1.3 (see above) |
| Cognitive | Experiential trial order: random vs ascending | Experiential level at T=5: 0.5833 vs 0.6114 (K=3); J-E DiD at T=5: +0.007 [0.004, 0.010], at T=10: +0.009 [0.007, 0.012]; gone by T=50 (-0.002 [-0.004, 0.000]) |
| Cognitive | `constrained` = 0 (existing parameter) | J-E at T=50 doubles at K=3 (+0.004 to +0.008, DiD +0.004 [0.002, 0.006]) |
| Imitation | Practices copied: random beta of N vs the beta lowest-indexed decisions | see the next table: the benefit of imitation shrinks by 60% (K=2) and vanishes (K=8) |
| Aspiration | Initial level; tie at P = L | Performance of purely historical aspiration at T=100: 0.571 (initial = performance, production), 0.562 (mean of initial performance), 0.661 (best initial performance), 0.500 (zero initial level, or P = L counted as above); the social-minus-historical effect is 0.116 [0.114, 0.119] in production, 0.188 (zero, and tie-as-above), 0.126 (mean), 0.026 (best). At social weight 0.5 the T=100 performance is the same under all of them (within 0.001, all intervals include 0) while T=10 differs by up to 0.103 |
| Aspiration | Step probabilities (existing parameters) | Relative to always-searching (perf 0.6934) at w=0: above_ppm 0.1 matches it (-0.0007 [-0.0018, +0.0003]) with 14% of the attempts; above 0 with below 0.5 or 0.1 loses 0.123 |
| Local search (coarse resolution only) | Ties accepted | At 2-bit contributions performance T=50 +0.025 [0.023, 0.027] over strict, and jump effect halves (0.0063 vs 0.0132); at 4 bits +0.005. Moves per run rise from 136 to 678 (neutral drift on plateaus) |

### Reverse, or remove the headline contrast
| Mechanism | Choice | Headline contrast under production | Under the alternative |
|---|---|---|---|
| Imitation | Practices copied = the beta lowest-indexed decisions instead of a random subset | beta 5 minus 0, scaled performance, T=100: K=2 +0.062 [0.056, 0.068]; K=8 +0.123 [0.115, 0.130]; T=10, K=8: +0.035 [0.025, 0.045] | K=2 +0.025 [0.020, 0.030] (DiD -0.037 [-0.043, -0.031]); K=8 -0.001 [-0.012, +0.010] (DiD -0.124 [-0.135, -0.112]); T=10, K=8 +0.003 [-0.007, +0.013]. Distinct forms at T=100 rise by +2.4 to +3.0 (K=8). Copying the same decisions every time cannot spread diversity |
| Cognitive | Joint-firm tick 1 = cognitive choice only (production) vs also one experiential trial | K=7: J-E at T=1 -0.030 [-0.033, -0.026], T=2 -0.012 [-0.015, -0.009] | +0.015 [+0.012, +0.018] at T=1 and +0.014 [+0.011, +0.017] at T=2 (sign reverses); K=3 T=1: +0.009 to +0.042. Gone by T=50 (DiD -0.000 [-0.002, +0.001]) |
| Cognitive | `constrained` = 0 (existing) | K=7, T=50: J-E -0.003 [-0.006, -0.001] | +0.003 [+0.001, +0.005] (sign reverses, but both values are below 0.01) |
| Cognitive | `choice` = random (existing control) | K=3 J-E at T=50 +0.004 [0.002, 0.007] | -0.035 [-0.037, -0.032]: the joint advantage comes from the argmax, as `firm.md` says |
| Aspiration | Best initial performance as initial level | Historical-only aspiration nearly stops searching (224 attempts per 5,000 firm-ticks; 7.7 of 50 firms at a local optimum) | 1,102 attempts, 26.1 firms at optimum; the social effect on performance shrinks from +0.116 to +0.026 [+0.024, +0.028] |

## Declared choices that matter (in the outputs of this engine at these sizes)
1. **Aspiration: initial aspiration level (and the P = L tie with it).** The `firm.md` statement that a firm with only historical aspiration "stops as soon as its first move succeeds" is a consequence of starting the level at initial performance. With a lower start (zero) the same firms search 0 times in 100 ticks (the first tick counts as above); with the best initial performance as start they search 1,102 times. The benefit of social aspiration is 0.116, 0.188 or 0.026 depending on this choice.
2. **Imitation: which practices are copied.** A keyed random subset each time versus always the lowest-indexed ones turns a benefit of +0.123 (K=8, T=100) into -0.001. The random-subset choice is declared in `rules.py`; the source text I did not re-check for it here.
3. **Cognitive search: what a joint firm does in tick 1** (cognitive choice only vs also a trial), the experiential **trial order**, and `constrained`. They move the early joint-versus-experiential gap and, at K=7, its sign at T=1 to T=2; none changes the T=50 gap by more than 0.007 (the random-choice control, a different question, moves it by 0.039).
4. **Aspiration and jump step values** (`below_ppm`, `above_ppm`, `probability_ppm`) set the size of the effects; the sign is stable.
5. **Tie rules, but only if ties exist.** At the production 16-bit resolution every tie rule tested (weak vs strict acceptance, best-firm ties, local-alternative ties, argmax ties, raw vs scaled ranking) changes no performance in 200 seeds (the only trace: weak acceptance lowers distinct forms by 0.01 at K=2). At 2 to 4 bits weak acceptance changes performance by +0.005 to +0.025 and halves the jump effect. The production resolution therefore makes ties a non-issue; it is itself a choice (the paper has continuous contributions), and I only coarsened it, never refined it.
6. **Local search: one move per tick, and fixed vs random examination order.** Transient (T <= 5) for performance (random order: T=5 -0.003 to -0.005); the fixed order also lowers distinct forms at T=50 by 0.6 to 1.7.

Do not matter here: random vs successive neighbours (for N=10, K <= 8), snapshot vs sequential template, tie rules at 16 bits, jump-vs-local order, representation subset, social read timing.

## Could not be assessed
- **Contribution resolution upward** (continuous values): integers of 16 bits are already tie-free here; no finer setting exists to compare.
- **Discriminant imitation / private landscapes** (S < N): only S = N was run, so the best-firm tie rule and ranking rules were tested only where ties mean identical forms. Not measured.
- **Sizes beyond N = 10** (cognitive search is capped at N <= 16 by design); population size and horizon beyond those listed; K = 9.
- **Declared choices with no alternative implemented:** aspiration search act (first improvement vs best improvement vs fixed step), performance = raw fitness vs relative, the Philox draw-to-integer mapping (`below`, floor of x*n/2^32), the keyed-permutation construction (only order fixed vs random tested), the clone design, and `search.local_then_imitate` local search being best-improvement by the paper. Not measured.
- **Survival, births, shocks, slack, competition**: not built, so sensitivity of any claim involving them is undefined.
- Random vs successive is confounded with landscape realisation (different tables under the same seed); the pairing only removes initial-form variance.
- Production hashes of `search.*` were not changed; this analysis says nothing about whether the production defaults are the best choice, only what each alternative does.

## Production changes needed
None for the results above. If any alternative is to become a real option, it needs: a `world.contribution_bits` parameter (now a module constant), `practices` (random / lowest) and `template` options in `search.local_then_imitate`, an `initial` option (performance / zero / mean / best) and a `tie` option in `search.aspiration`, and a `tick1_trial` option in `search.cognitive_experiential`. The scratch variants show each is a few lines and reproduce production exactly at the default.

## Reproduce
Requirements: Python 3 standard library only; repo at this commit plus the uncommitted firm engine files. From the repository root (about 2 to 10 minutes per study on 12 cores; the bootstrap report of the larger studies takes several minutes):

```
for s in landscape local jump imitate cognitive aspiration res_local res_imitate; do
  python3 scripts/sensitivity_firm.py run $s --seeds 200 --first-seed 101 --out /tmp/firm-sens-$s.json
  python3 scripts/sensitivity_firm.py report $s /tmp/firm-sens-$s.json > /tmp/firm-sens-$s.md
done
python3 -m unittest python/tests/test_firm_sensitivity.py     # from python/: python3 -m unittest tests.test_firm_sensitivity
```
Seeds 101 to 300 in every study; design record `experiments/firm-sensitivity-design.toml`. The engine's full state hash for every seed is stored in the run JSON (`hashes`), so a rerun can be checked cell by cell.

## Appendix: printed tables (unedited output of `report`)

### Study `landscape`

<!-- study landscape; 200 seeds 101..300; cells 12 -->
Mean over seeds (tick 50 unless stated): performance, distinct forms, firms at a local optimum (of 50).

| neighbours | K | arm | perf T=5 | perf T=50 | distinct T=50 | local optima T=50 |
|---|---|---|---|---|---|---|
| successive | 2 | local | 0.6849 | 0.7054 | 8.41 | 50.00 |
| successive | 2 | jump | 0.7015 | 0.7269 | 6.29 | 49.88 |
| successive | 5 | local | 0.6841 | 0.6941 | 22.78 | 50.00 |
| successive | 5 | jump | 0.6981 | 0.7319 | 14.09 | 49.87 |
| successive | 8 | local | 0.6648 | 0.6683 | 33.24 | 50.00 |
| successive | 8 | jump | 0.6773 | 0.7180 | 21.73 | 49.91 |
| random | 2 | local | 0.6798 | 0.7019 | 7.63 | 50.00 |
| random | 2 | jump | 0.6970 | 0.7229 | 5.71 | 49.87 |
| random | 5 | local | 0.6835 | 0.6939 | 21.46 | 50.00 |
| random | 5 | jump | 0.6975 | 0.7330 | 13.26 | 49.80 |
| random | 8 | local | 0.6651 | 0.6682 | 32.82 | 50.00 |
| random | 8 | jump | 0.6786 | 0.7190 | 21.39 | 49.89 |

Random minus successive neighbours (same seeds; the landscapes differ, so only initial forms are shared), mean difference [bootstrap 95%]:

| K | arm | perf T=5 | perf T=50 | distinct T=50 | local optima T=50 |
|---|---|---|---|---|---|
| 2 | local | -0.0051 [-0.0097, -0.0004] | -0.0035 [-0.0095, +0.0026] | -0.78 [-1.31, -0.21] | +0.00 [+0.00, +0.00] |
| 2 | jump | -0.0046 [-0.0098, +0.0006] | -0.0040 [-0.0100, +0.0020] | -0.57 [-0.97, -0.15] | -0.01 [-0.08, +0.05] |
| 5 | local | -0.0005 [-0.0030, +0.0020] | -0.0003 [-0.0030, +0.0025] | -1.31 [-1.84, -0.80] | +0.00 [+0.00, +0.00] |
| 5 | jump | -0.0007 [-0.0032, +0.0020] | +0.0011 [-0.0022, +0.0046] | -0.83 [-1.29, -0.35] | -0.07 [-0.14, +0.01] |
| 8 | local | +0.0003 [-0.0016, +0.0021] | -0.0001 [-0.0021, +0.0017] | -0.42 [-1.00, +0.14] | +0.00 [+0.00, +0.00] |
| 8 | jump | +0.0012 [-0.0005, +0.0030] | +0.0010 [-0.0012, +0.0032] | -0.34 [-0.79, +0.12] | -0.03 [-0.08, +0.03] |

Headline contrasts under each neighbour rule. Jump effect = (local+jump) - (local only) at T=50; K effect = K8 - K2 (local only); DiD = random minus successive:

| contrast | outcome | successive | random | DiD (random - successive) |
|---|---|---|---|---|
| jump effect K2 | perf T=50 | +0.0215 [+0.0197, +0.0233] | +0.0210 [+0.0193, +0.0228] | -0.0004 [-0.0032, +0.0022] |
| jump effect K5 | perf T=50 | +0.0378 [+0.0363, +0.0393] | +0.0391 [+0.0374, +0.0410] | +0.0013 [-0.0011, +0.0038] |
| jump effect K8 | perf T=50 | +0.0497 [+0.0484, +0.0508] | +0.0508 [+0.0496, +0.0521] | +0.0012 [-0.0006, +0.0030] |
| K effect (8 vs 2, local) | distinct T=50 | +24.8250 [+24.2100, +25.4600] | +25.1850 [+24.6100, +25.7750] | +0.3600 [-0.4500, +1.1600] |
| K effect (8 vs 2, local) | opt T=50 | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] |
| K effect (8 vs 2, local) | perf T=50 | -0.0371 [-0.0438, -0.0305] | -0.0337 [-0.0402, -0.0270] | +0.0034 [-0.0031, +0.0099] |

### Study `local`

<!-- study local; 200 seeds 101..300; cells 20 -->
Each variant minus baseline (random order, strict, one move per tick), paired seeds, mean difference [bootstrap 95%]. Performance in 0..1 (mean fitness / (N*65535)).

| variant | K | arm | perf T=1 | perf T=5 | perf T=10 | perf T=50 | distinct T=50 | local optima T=50 |
|---|---|---|---|---|---|---|---|---|
| asc | 2 | local | -0.002 [-0.004, -0.001] | -0.004 [-0.006, -0.003] | +0.002 [+0.001, +0.004] | +0.003 [+0.002, +0.004] | -0.72 [-0.88, -0.58] | +0.00 [+0.00, +0.00] |
| asc | 2 | jump10 | -0.002 [-0.004, -0.001] | -0.004 [-0.006, -0.002] | +0.002 [+0.001, +0.004] | +0.002 [+0.001, +0.003] | -0.56 [-0.72, -0.41] | +0.03 [-0.01, +0.07] |
| asc | 5 | local | -0.001 [-0.003, +0.000] | -0.003 [-0.004, -0.002] | -0.000 [-0.002, +0.001] | -0.000 [-0.002, +0.001] | -1.69 [-2.04, -1.33] | +0.00 [+0.00, +0.00] |
| asc | 5 | jump10 | -0.001 [-0.003, +0.000] | -0.003 [-0.004, -0.001] | -0.001 [-0.002, +0.001] | -0.001 [-0.002, +0.001] | -0.92 [-1.27, -0.56] | -0.05 [-0.10, +0.01] |
| desc | 2 | local | -0.003 [-0.004, -0.001] | -0.005 [-0.006, -0.003] | +0.002 [+0.001, +0.003] | +0.002 [+0.001, +0.003] | -0.63 [-0.80, -0.47] | +0.00 [+0.00, +0.00] |
| desc | 2 | jump10 | -0.002 [-0.004, -0.001] | -0.004 [-0.006, -0.002] | +0.002 [+0.001, +0.003] | +0.002 [+0.000, +0.003] | -0.58 [-0.74, -0.42] | +0.03 [-0.01, +0.06] |
| desc | 5 | local | -0.002 [-0.003, -0.001] | -0.003 [-0.005, -0.002] | -0.001 [-0.002, +0.000] | -0.001 [-0.002, +0.000] | -1.35 [-1.71, -1.01] | +0.00 [+0.00, +0.00] |
| desc | 5 | jump10 | -0.002 [-0.003, -0.001] | -0.003 [-0.005, -0.002] | -0.001 [-0.003, -0.000] | -0.001 [-0.002, -0.000] | -0.78 [-1.13, -0.42] | -0.03 [-0.07, +0.01] |
| weak | 2 | local | -0.000 [-0.000, +0.000] | -0.000 [-0.000, +0.000] | -0.000 [-0.000, +0.000] | -0.000 [-0.000, +0.000] | -0.01 [-0.01, +0.00] | +0.00 [+0.00, +0.00] |
| weak | 2 | jump10 | -0.000 [-0.000, +0.000] | -0.000 [-0.000, +0.000] | -0.000 [-0.000, +0.000] | -0.000 [-0.000, +0.000] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| weak | 5 | local | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| weak | 5 | jump10 | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| climb | 2 | local | +0.151 [+0.147, +0.156] | +0.020 [+0.019, +0.022] | +0.000 [-0.001, +0.001] | -0.000 [-0.001, +0.000] | +0.03 [-0.08, +0.13] | +0.00 [+0.00, +0.00] |
| climb | 2 | jump10 | +0.149 [+0.144, +0.153] | +0.018 [+0.017, +0.020] | -0.000 [-0.001, +0.001] | -0.000 [-0.001, +0.001] | -0.01 [-0.12, +0.10] | +0.07 [+0.03, +0.11] |
| climb | 5 | local | +0.123 [+0.120, +0.125] | +0.008 [+0.007, +0.009] | -0.002 [-0.003, -0.001] | -0.002 [-0.003, -0.001] | +0.21 [-0.10, +0.53] | +0.00 [+0.00, +0.00] |
| climb | 5 | jump10 | +0.121 [+0.118, +0.123] | +0.008 [+0.007, +0.009] | -0.001 [-0.002, -0.000] | -0.001 [-0.002, -0.000] | +0.14 [-0.15, +0.46] | +0.01 [-0.03, +0.06] |

Headline contrast (jump10 - local only, perf T=50) per variant; DiD vs baseline:

| variant | K | jump effect | DiD vs baseline |
|---|---|---|---|
| baseline | 2 | +0.0049 [+0.0043, +0.0055] |  |
| baseline | 5 | +0.0094 [+0.0086, +0.0101] |  |
| asc | 2 | +0.0042 [+0.0036, +0.0048] | -0.0007 [-0.0013, -0.0001] |
| asc | 5 | +0.0091 [+0.0084, +0.0098] | -0.0003 [-0.0009, +0.0004] |
| desc | 2 | +0.0044 [+0.0038, +0.0050] | -0.0005 [-0.0012, +0.0000] |
| desc | 5 | +0.0092 [+0.0084, +0.0099] | -0.0002 [-0.0009, +0.0005] |
| weak | 2 | +0.0049 [+0.0043, +0.0055] | -0.0000 [-0.0000, +0.0000] |
| weak | 5 | +0.0094 [+0.0086, +0.0101] | +0.0000 [+0.0000, +0.0000] |
| climb | 2 | +0.0051 [+0.0045, +0.0056] | +0.0001 [-0.0003, +0.0006] |
| climb | 5 | +0.0100 [+0.0093, +0.0108] | +0.0007 [+0.0001, +0.0013] |

First tick where mean performance differs: see T=1 column. Baseline levels (mean over seeds):

| K | arm | perf T=1 | T=5 | T=10 | T=50 | distinct T=50 | optima T=50 |
|---|---|---|---|---|---|---|---|
| 2 | local | 0.5540 | 0.6849 | 0.7051 | 0.7054 | 8.41 | 50.00 |
| 2 | jump10 | 0.5567 | 0.6873 | 0.7064 | 0.7082 | 8.20 | 49.91 |
| 5 | local | 0.5697 | 0.6841 | 0.6940 | 0.6941 | 22.78 | 50.00 |
| 5 | jump10 | 0.5720 | 0.6858 | 0.6962 | 0.6996 | 21.21 | 49.92 |

### Study `jump`

<!-- study jump; 200 seeds 101..300; cells 22 -->
Mean performance, distinct forms, local optima (of 50) at T=50, by jump probability and rule order.

| K | p (ppm) | order | perf T=5 | perf T=50 | distinct T=50 | optima T=50 |
|---|---|---|---|---|---|---|
| 2 | none | local only | 0.6849 | 0.7054 | 8.41 | 50.00 |
| 2 | 1000000 | local_first | 0.7015 | 0.7269 | 6.29 | 49.88 |
| 2 | 1000000 | jump_first | 0.7056 | 0.7270 | 6.25 | 49.96 |
| 2 | 300000 | local_first | 0.6915 | 0.7167 | 7.74 | 49.84 |
| 2 | 300000 | jump_first | 0.6941 | 0.7169 | 7.63 | 49.93 |
| 2 | 100000 | local_first | 0.6873 | 0.7104 | 8.20 | 49.91 |
| 2 | 100000 | jump_first | 0.6882 | 0.7105 | 8.12 | 49.96 |
| 2 | 10000 | local_first | 0.6852 | 0.7062 | 8.39 | 49.99 |
| 2 | 10000 | jump_first | 0.6852 | 0.7062 | 8.41 | 49.99 |
| 2 | 1000 | local_first | 0.6850 | 0.7055 | 8.41 | 50.00 |
| 2 | 1000 | jump_first | 0.6850 | 0.7055 | 8.41 | 50.00 |
| 5 | none | local only | 0.6841 | 0.6941 | 22.78 | 50.00 |
| 5 | 1000000 | local_first | 0.6981 | 0.7319 | 14.09 | 49.87 |
| 5 | 1000000 | jump_first | 0.6998 | 0.7319 | 14.09 | 49.97 |
| 5 | 300000 | local_first | 0.6890 | 0.7145 | 18.69 | 49.84 |
| 5 | 300000 | jump_first | 0.6900 | 0.7145 | 18.59 | 49.96 |
| 5 | 100000 | local_first | 0.6858 | 0.7035 | 21.21 | 49.92 |
| 5 | 100000 | jump_first | 0.6861 | 0.7033 | 21.11 | 49.98 |
| 5 | 10000 | local_first | 0.6843 | 0.6953 | 22.55 | 49.99 |
| 5 | 10000 | jump_first | 0.6844 | 0.6953 | 22.55 | 50.00 |
| 5 | 1000 | local_first | 0.6841 | 0.6942 | 22.75 | 50.00 |
| 5 | 1000 | jump_first | 0.6841 | 0.6943 | 22.75 | 50.00 |

Jump effect (cell minus local only), perf T=50, paired seeds, [bootstrap 95%]; and jump_first minus local_first at the same p:

| K | p (ppm) | jump effect, local first | jump effect, jump first | jump_first - local_first (perf T=50) | same for distinct T=50 | same for optima T=50 |
|---|---|---|---|---|---|---|
| 2 | 1000000 | +0.0215 [+0.0197, +0.0233] | +0.0215 [+0.0198, +0.0233] | +0.0001 [-0.0003, +0.0004] | -0.04 [-0.14, +0.07] | +0.08 [+0.04, +0.13] |
| 2 | 300000 | +0.0113 [+0.0102, +0.0125] | +0.0115 [+0.0103, +0.0127] | +0.0002 [-0.0002, +0.0005] | -0.11 [-0.20, -0.03] | +0.09 [+0.06, +0.13] |
| 2 | 100000 | +0.0049 [+0.0043, +0.0055] | +0.0051 [+0.0044, +0.0057] | +0.0002 [-0.0001, +0.0004] | -0.09 [-0.14, -0.03] | +0.06 [+0.03, +0.09] |
| 2 | 10000 | +0.0007 [+0.0006, +0.0009] | +0.0008 [+0.0005, +0.0010] | +0.0000 [-0.0001, +0.0001] | +0.01 [-0.01, +0.04] | +0.01 [+0.00, +0.01] |
| 2 | 1000 | +0.0001 [+0.0000, +0.0001] | +0.0001 [+0.0000, +0.0001] | +0.0000 [-0.0000, +0.0000] | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| 5 | 1000000 | +0.0378 [+0.0363, +0.0393] | +0.0378 [+0.0361, +0.0394] | -0.0000 [-0.0005, +0.0005] | -0.01 [-0.22, +0.20] | +0.10 [+0.06, +0.14] |
| 5 | 300000 | +0.0204 [+0.0193, +0.0215] | +0.0204 [+0.0193, +0.0215] | +0.0000 [-0.0004, +0.0005] | -0.10 [-0.29, +0.09] | +0.12 [+0.07, +0.17] |
| 5 | 100000 | +0.0094 [+0.0086, +0.0101] | +0.0092 [+0.0085, +0.0100] | -0.0001 [-0.0004, +0.0002] | -0.11 [-0.24, +0.02] | +0.06 [+0.02, +0.09] |
| 5 | 10000 | +0.0012 [+0.0010, +0.0015] | +0.0012 [+0.0010, +0.0015] | -0.0000 [-0.0001, +0.0001] | +0.00 [-0.06, +0.06] | +0.01 [+0.00, +0.01] |
| 5 | 1000 | +0.0001 [+0.0001, +0.0002] | +0.0001 [+0.0000, +0.0002] | +0.0000 [-0.0000, +0.0001] | +0.00 [-0.01, +0.01] | +0.00 [+0.00, +0.00] |

### Study `res_local`

<!-- study res_local; 200 seeds 101..300; cells 18 -->
Mean over seeds at T=50: performance (0..1), firms at a local optimum (of 50; ties count as not better), distinct forms; then paired differences from `strict`.

| bits | variant | arm | perf T=10 | perf T=50 | optima T=50 | distinct T=50 | moves T=50 |
|---|---|---|---|---|---|---|---|
| 16 | strict | local | 0.6940 | 0.6941 | 50.00 | 22.78 | 172.43 |
| 16 | strict | jump10 | 0.6962 | 0.7035 | 49.92 | 21.21 | 184.45 |
| 16 | weak | local | 0.6940 | 0.6941 | 50.00 | 22.78 | 172.43 |
| 16 | weak | jump10 | 0.6962 | 0.7035 | 49.92 | 21.21 | 184.45 |
| 16 | asc_strict | local | 0.6937 | 0.6938 | 50.00 | 21.09 | 179.50 |
| 16 | asc_strict | jump10 | 0.6956 | 0.7029 | 49.87 | 20.30 | 190.69 |
| 4 | strict | local | 0.7047 | 0.7047 | 50.00 | 23.84 | 162.55 |
| 4 | strict | jump10 | 0.7072 | 0.7147 | 49.92 | 22.22 | 173.69 |
| 4 | weak | local | 0.7082 | 0.7095 | 50.00 | 22.25 | 300.09 |
| 4 | weak | jump10 | 0.7105 | 0.7185 | 49.91 | 20.76 | 307.15 |
| 4 | asc_strict | local | 0.7042 | 0.7043 | 50.00 | 22.52 | 169.16 |
| 4 | asc_strict | jump10 | 0.7065 | 0.7143 | 49.91 | 21.48 | 179.68 |
| 2 | strict | local | 0.7410 | 0.7410 | 50.00 | 27.55 | 136.19 |
| 2 | strict | jump10 | 0.7443 | 0.7542 | 49.95 | 25.48 | 145.91 |
| 2 | weak | local | 0.7564 | 0.7660 | 49.99 | 20.49 | 678.48 |
| 2 | weak | jump10 | 0.7586 | 0.7723 | 49.94 | 19.74 | 686.06 |
| 2 | asc_strict | local | 0.7406 | 0.7406 | 50.00 | 26.10 | 138.94 |
| 2 | asc_strict | jump10 | 0.7437 | 0.7537 | 49.95 | 24.82 | 148.34 |

| bits | variant minus strict | arm | perf T=10 | perf T=50 | optima T=50 |
|---|---|---|---|---|---|
| 16 | weak | local | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.00 [+0.00, +0.00] |
| 16 | weak | jump10 | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0.00 [+0.00, +0.00] |
| 16 | asc_strict | local | -0.0003 [-0.0017, +0.0010] | -0.0003 [-0.0016, +0.0010] | +0.00 [+0.00, +0.00] |
| 16 | asc_strict | jump10 | -0.0006 [-0.0019, +0.0007] | -0.0005 [-0.0017, +0.0007] | -0.05 [-0.10, +0.01] |
| 4 | weak | local | +0.0035 [+0.0029, +0.0042] | +0.0049 [+0.0041, +0.0056] | +0.00 [+0.00, +0.00] |
| 4 | weak | jump10 | +0.0033 [+0.0026, +0.0040] | +0.0038 [+0.0032, +0.0045] | -0.01 [-0.04, +0.03] |
| 4 | asc_strict | local | -0.0004 [-0.0018, +0.0010] | -0.0003 [-0.0017, +0.0010] | +0.00 [+0.00, +0.00] |
| 4 | asc_strict | jump10 | -0.0007 [-0.0020, +0.0006] | -0.0005 [-0.0016, +0.0007] | -0.01 [-0.07, +0.04] |
| 2 | weak | local | +0.0153 [+0.0139, +0.0168] | +0.0250 [+0.0234, +0.0266] | -0.01 [-0.01, +0.00] |
| 2 | weak | jump10 | +0.0143 [+0.0130, +0.0158] | +0.0180 [+0.0167, +0.0195] | -0.01 [-0.04, +0.01] |
| 2 | asc_strict | local | -0.0004 [-0.0020, +0.0012] | -0.0004 [-0.0020, +0.0012] | +0.00 [+0.00, +0.00] |
| 2 | asc_strict | jump10 | -0.0005 [-0.0021, +0.0010] | -0.0005 [-0.0019, +0.0009] | -0.01 [-0.04, +0.03] |

Headline contrast (jump10 - local, perf T=50) per variant and resolution:

| bits | variant | jump effect |
|---|---|---|
| 16 | strict | +0.0094 [+0.0086, +0.0101] |
| 16 | weak | +0.0094 [+0.0086, +0.0101] |
| 16 | asc_strict | +0.0091 [+0.0084, +0.0098] |
| 4 | strict | +0.0101 [+0.0093, +0.0109] |
| 4 | weak | +0.0090 [+0.0082, +0.0098] |
| 4 | asc_strict | +0.0099 [+0.0092, +0.0107] |
| 2 | strict | +0.0132 [+0.0123, +0.0141] |
| 2 | weak | +0.0063 [+0.0055, +0.0070] |
| 2 | asc_strict | +0.0131 [+0.0121, +0.0141] |

### Study `imitate`

<!-- study imitate; 200 seeds 101..300; cells 42 -->
Scaled performance (0..1). Headline contrast = beta effect: (beta - 0) at T=4, 10, 100, baseline mean [bootstrap 95%]:

| K | beta | beta effect T=4 | T=10 | T=100 | baseline level T=100 | distinct T=100 | optima T=100 (of 5) |
|---|---|---|---|---|---|---|---|
| 2 | 2 | -0.014 [-0.018, -0.010] | +0.004 [-0.003, +0.010] | +0.059 [+0.053, +0.065] | 0.9937 | 1.18 | 4.95 |
| 2 | 5 | -0.016 [-0.021, -0.011] | +0.037 [+0.031, +0.044] | +0.062 [+0.056, +0.068] | 0.9966 | 1.00 | 5.00 |
| 8 | 2 | -0.057 [-0.067, -0.048] | -0.031 [-0.041, -0.021] | +0.117 [+0.107, +0.126] | 0.9344 | 1.57 | 4.82 |
| 8 | 5 | -0.071 [-0.082, -0.061] | +0.035 [+0.025, +0.045] | +0.123 [+0.115, +0.130] | 0.9406 | 1.00 | 5.00 |

Each variant minus baseline at the same (K, beta), paired seeds (scaled performance T=4 / T=10 / T=100; distinct T=100):

| variant | K | beta | scaled T=4 | scaled T=10 | scaled T=100 | distinct T=100 |
|---|---|---|---|---|---|---|
| template_sequential | 2 | 0 | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] |
| template_sequential | 2 | 2 | -0.002 [-0.003, -0.001] | -0.000 [-0.001, +0.001] | +0.000 [+0.000, +0.000] | -0.005 [-0.015, +0.000] |
| template_sequential | 2 | 5 | -0.002 [-0.005, -0.000] | +0.001 [+0.000, +0.003] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] |
| template_sequential | 8 | 0 | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] |
| template_sequential | 8 | 2 | -0.000 [-0.003, +0.003] | -0.000 [-0.004, +0.004] | -0.001 [-0.006, +0.004] | +0.070 [-0.010, +0.155] |
| template_sequential | 8 | 5 | -0.002 [-0.006, +0.001] | +0.007 [+0.002, +0.012] | +0.001 [-0.002, +0.003] | +0.000 [+0.000, +0.000] |
| best_ties_high | 2 | 0 | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] |
| best_ties_high | 2 | 2 | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] |
| best_ties_high | 2 | 5 | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] |
| best_ties_high | 8 | 0 | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] |
| best_ties_high | 8 | 2 | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] |
| best_ties_high | 8 | 5 | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] |
| local_ties_high | 2 | 0 | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] |
| local_ties_high | 2 | 2 | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] |
| local_ties_high | 2 | 5 | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] |
| local_ties_high | 8 | 0 | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] |
| local_ties_high | 8 | 2 | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] |
| local_ties_high | 8 | 5 | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] |
| local_ties_random | 2 | 0 | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] |
| local_ties_random | 2 | 2 | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] |
| local_ties_random | 2 | 5 | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] |
| local_ties_random | 8 | 0 | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] |
| local_ties_random | 8 | 2 | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] |
| local_ties_random | 8 | 5 | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] |
| practices_lowest | 2 | 0 | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] |
| practices_lowest | 2 | 2 | +0.004 [+0.001, +0.008] | +0.003 [-0.004, +0.009] | -0.052 [-0.058, -0.045] | +1.705 [+1.555, +1.850] |
| practices_lowest | 2 | 5 | +0.013 [+0.009, +0.018] | -0.013 [-0.019, -0.007] | -0.037 [-0.043, -0.031] | +1.180 [+1.055, +1.305] |
| practices_lowest | 8 | 0 | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] |
| practices_lowest | 8 | 2 | +0.009 [+0.000, +0.018] | +0.016 [+0.005, +0.027] | -0.133 [-0.146, -0.122] | +3.005 [+2.875, +3.130] |
| practices_lowest | 8 | 5 | +0.003 [-0.007, +0.012] | -0.032 [-0.044, -0.019] | -0.124 [-0.135, -0.112] | +2.420 [+2.280, +2.555] |
| rank_raw | 2 | 0 | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] |
| rank_raw | 2 | 2 | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] |
| rank_raw | 2 | 5 | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] |
| rank_raw | 8 | 0 | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] |
| rank_raw | 8 | 2 | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] |
| rank_raw | 8 | 5 | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] |

Headline contrast under each variant: beta effect (beta=5 minus beta=0) on scaled performance at T=100 and T=10; DiD vs baseline:

| variant | K | effect T=10 | DiD T=10 | effect T=100 | DiD T=100 |
|---|---|---|---|---|---|
| baseline | 2 | +0.037 [+0.031, +0.044] |  | +0.062 [+0.056, +0.068] |  |
| baseline | 8 | +0.035 [+0.025, +0.045] |  | +0.123 [+0.115, +0.130] |  |
| template_sequential | 2 | +0.039 [+0.032, +0.045] | +0.001 [+0.000, +0.003] | +0.062 [+0.056, +0.068] | +0.000 [+0.000, +0.000] |
| template_sequential | 8 | +0.042 [+0.033, +0.051] | +0.007 [+0.002, +0.012] | +0.124 [+0.116, +0.131] | +0.001 [-0.002, +0.003] |
| best_ties_high | 2 | +0.037 [+0.031, +0.044] | +0.000 [+0.000, +0.000] | +0.062 [+0.056, +0.068] | +0.000 [+0.000, +0.000] |
| best_ties_high | 8 | +0.035 [+0.025, +0.045] | +0.000 [+0.000, +0.000] | +0.123 [+0.115, +0.130] | +0.000 [+0.000, +0.000] |
| local_ties_high | 2 | +0.037 [+0.031, +0.044] | +0.000 [+0.000, +0.000] | +0.062 [+0.056, +0.068] | +0.000 [+0.000, +0.000] |
| local_ties_high | 8 | +0.035 [+0.025, +0.045] | +0.000 [+0.000, +0.000] | +0.123 [+0.115, +0.130] | +0.000 [+0.000, +0.000] |
| local_ties_random | 2 | +0.037 [+0.031, +0.044] | +0.000 [+0.000, +0.000] | +0.062 [+0.056, +0.068] | +0.000 [+0.000, +0.000] |
| local_ties_random | 8 | +0.035 [+0.025, +0.045] | +0.000 [+0.000, +0.000] | +0.123 [+0.115, +0.130] | +0.000 [+0.000, +0.000] |
| practices_lowest | 2 | +0.024 [+0.019, +0.029] | -0.013 [-0.019, -0.007] | +0.025 [+0.020, +0.030] | -0.037 [-0.043, -0.031] |
| practices_lowest | 8 | +0.003 [-0.007, +0.013] | -0.032 [-0.044, -0.019] | -0.001 [-0.012, +0.010] | -0.124 [-0.135, -0.112] |
| rank_raw | 2 | +0.037 [+0.031, +0.044] | +0.000 [+0.000, +0.000] | +0.062 [+0.056, +0.068] | +0.000 [+0.000, +0.000] |
| rank_raw | 8 | +0.035 [+0.025, +0.045] | +0.000 [+0.000, +0.000] | +0.123 [+0.115, +0.130] | +0.000 [+0.000, +0.000] |

### Study `res_imitate`

<!-- study res_imitate; 200 seeds 101..300; cells 30 -->
Scaled performance (0..1) and distinct forms at T=100, mean over seeds; paired difference of each variant from baseline at the same resolution [bootstrap 95%].

| bits | variant | beta | scaled T=4 | scaled T=10 | scaled T=100 | distinct T=100 | baseline level T=100 |
|---|---|---|---|---|---|---|---|
| 16 | best_ties_high | 0 | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | 0.9345 |
| 16 | best_ties_high | 5 | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | 0.9966 |
| 16 | local_ties_high | 0 | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | 0.9345 |
| 16 | local_ties_high | 5 | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | 0.9966 |
| 16 | local_ties_random | 0 | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | 0.9345 |
| 16 | local_ties_random | 5 | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | 0.9966 |
| 16 | rank_raw | 0 | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | 0.9345 |
| 16 | rank_raw | 5 | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | 0.9966 |
| 4 | best_ties_high | 0 | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | 0.9309 |
| 4 | best_ties_high | 5 | -0.001 [-0.003, -0.000] | +0.000 [-0.002, +0.002] | +0.000 [-0.001, +0.001] | +0.000 [+0.000, +0.000] | 0.9963 |
| 4 | local_ties_high | 0 | -0.001 [-0.003, +0.001] | -0.001 [-0.002, +0.001] | -0.001 [-0.002, +0.001] | -0.050 [-0.110, +0.015] | 0.9309 |
| 4 | local_ties_high | 5 | -0.001 [-0.003, +0.001] | -0.001 [-0.004, +0.003] | -0.001 [-0.002, +0.000] | +0.000 [+0.000, +0.000] | 0.9963 |
| 4 | local_ties_random | 0 | +0.000 [-0.001, +0.001] | +0.000 [-0.001, +0.001] | +0.000 [-0.001, +0.001] | -0.020 [-0.070, +0.030] | 0.9309 |
| 4 | local_ties_random | 5 | +0.000 [-0.001, +0.002] | +0.000 [-0.002, +0.003] | -0.000 [-0.001, +0.000] | +0.000 [+0.000, +0.000] | 0.9963 |
| 4 | rank_raw | 0 | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | 0.9309 |
| 4 | rank_raw | 5 | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | 0.9963 |
| 2 | best_ties_high | 0 | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | 0.9155 |
| 2 | best_ties_high | 5 | +0.004 [+0.001, +0.008] | +0.002 [-0.003, +0.007] | -0.002 [-0.005, +0.000] | +0.000 [+0.000, +0.000] | 0.9943 |
| 2 | local_ties_high | 0 | +0.003 [-0.000, +0.005] | +0.003 [-0.001, +0.006] | +0.003 [-0.001, +0.006] | -0.055 [-0.150, +0.040] | 0.9155 |
| 2 | local_ties_high | 5 | +0.003 [-0.002, +0.008] | +0.004 [-0.001, +0.009] | -0.001 [-0.004, +0.002] | +0.000 [+0.000, +0.000] | 0.9943 |
| 2 | local_ties_random | 0 | +0.000 [-0.002, +0.003] | +0.000 [-0.002, +0.003] | +0.000 [-0.002, +0.003] | +0.000 [-0.075, +0.075] | 0.9155 |
| 2 | local_ties_random | 5 | -0.001 [-0.005, +0.003] | +0.004 [+0.000, +0.008] | +0.000 [-0.002, +0.002] | +0.000 [+0.000, +0.000] | 0.9943 |
| 2 | rank_raw | 0 | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | 0.9155 |
| 2 | rank_raw | 5 | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | 0.9943 |

Headline contrast: beta effect (beta=5 minus 0) on scaled performance T=100, per variant and resolution:

| bits | variant | beta effect T=100 | DiD vs baseline |
|---|---|---|---|
| 16 | baseline | +0.062 [+0.056, +0.068] |  |
| 16 | best_ties_high | +0.062 [+0.056, +0.068] | +0.000 [+0.000, +0.000] |
| 16 | local_ties_high | +0.062 [+0.056, +0.068] | +0.000 [+0.000, +0.000] |
| 16 | local_ties_random | +0.062 [+0.056, +0.068] | +0.000 [+0.000, +0.000] |
| 16 | rank_raw | +0.062 [+0.056, +0.068] | +0.000 [+0.000, +0.000] |
| 4 | baseline | +0.065 [+0.060, +0.071] |  |
| 4 | best_ties_high | +0.066 [+0.060, +0.071] | +0.000 [-0.001, +0.001] |
| 4 | local_ties_high | +0.065 [+0.060, +0.071] | -0.000 [-0.002, +0.002] |
| 4 | local_ties_random | +0.065 [+0.059, +0.071] | -0.001 [-0.002, +0.001] |
| 4 | rank_raw | +0.065 [+0.060, +0.071] | +0.000 [+0.000, +0.000] |
| 2 | baseline | +0.079 [+0.073, +0.085] |  |
| 2 | best_ties_high | +0.077 [+0.071, +0.083] | -0.002 [-0.005, +0.000] |
| 2 | local_ties_high | +0.075 [+0.069, +0.082] | -0.004 [-0.008, +0.000] |
| 2 | local_ties_random | +0.079 [+0.072, +0.085] | -0.000 [-0.004, +0.003] |
| 2 | rank_raw | +0.079 [+0.073, +0.085] | +0.000 [+0.000, +0.000] |

### Study `cognitive`

<!-- study cognitive; 200 seeds 101..300; cells 16 -->
Headline contrast = joint minus experiential performance (same run, clones), mean over seeds [bootstrap 95%]:

| variant | K | J-E T=1 | J-E T=2 | J-E T=5 | J-E T=10 | J-E T=50 | J level T=5 | E level T=5 |
|---|---|---|---|---|---|---|---|---|
| baseline | 3 | +0.009 [+0.006, +0.012] | +0.017 [+0.014, +0.020] | +0.027 [+0.024, +0.030] | +0.028 [+0.025, +0.030] | +0.004 [+0.002, +0.007] | 0.6382 | 0.6114 |
| baseline | 7 | -0.030 [-0.033, -0.026] | -0.012 [-0.015, -0.009] | +0.003 [+0.001, +0.006] | +0.007 [+0.005, +0.009] | -0.003 [-0.006, -0.001] | 0.6217 | 0.6184 |
| rep_first | 3 | +0.017 [+0.014, +0.021] | +0.024 [+0.021, +0.027] | +0.030 [+0.027, +0.034] | +0.029 [+0.025, +0.032] | +0.004 [+0.000, +0.008] | 0.6418 | 0.6114 |
| rep_first | 7 | -0.026 [-0.030, -0.023] | -0.009 [-0.012, -0.006] | +0.004 [+0.001, +0.006] | +0.007 [+0.004, +0.010] | -0.005 [-0.008, -0.002] | 0.6220 | 0.6184 |
| rep_spread | 3 | +0.007 [+0.004, +0.011] | +0.015 [+0.012, +0.019] | +0.024 [+0.021, +0.027] | +0.025 [+0.021, +0.029] | +0.002 [-0.002, +0.006] | 0.6355 | 0.6114 |
| rep_spread | 7 | -0.027 [-0.031, -0.024] | -0.009 [-0.012, -0.005] | +0.004 [+0.002, +0.007] | +0.007 [+0.004, +0.010] | -0.004 [-0.007, -0.001] | 0.6227 | 0.6184 |
| tie_high | 3 | +0.009 [+0.006, +0.012] | +0.017 [+0.014, +0.020] | +0.027 [+0.024, +0.030] | +0.028 [+0.025, +0.030] | +0.004 [+0.002, +0.007] | 0.6382 | 0.6114 |
| tie_high | 7 | -0.030 [-0.033, -0.026] | -0.012 [-0.015, -0.009] | +0.003 [+0.001, +0.006] | +0.007 [+0.005, +0.009] | -0.003 [-0.006, -0.001] | 0.6217 | 0.6184 |
| order_asc | 3 | +0.010 [+0.007, +0.013] | +0.032 [+0.029, +0.035] | +0.034 [+0.031, +0.037] | +0.037 [+0.034, +0.040] | +0.003 [+0.000, +0.005] | 0.6174 | 0.5833 |
| order_asc | 7 | -0.030 [-0.034, -0.027] | +0.003 [+0.000, +0.007] | +0.007 [+0.005, +0.010] | +0.011 [+0.009, +0.013] | -0.002 [-0.004, +0.000] | 0.6143 | 0.6068 |
| tick1_trial | 3 | +0.042 [+0.038, +0.045] | +0.043 [+0.039, +0.046] | +0.039 [+0.036, +0.042] | +0.032 [+0.030, +0.035] | +0.004 [+0.002, +0.007] | 0.6505 | 0.6114 |
| tick1_trial | 7 | +0.015 [+0.012, +0.018] | +0.014 [+0.011, +0.017] | +0.015 [+0.012, +0.018] | +0.011 [+0.008, +0.013] | -0.004 [-0.006, -0.002] | 0.6334 | 0.6184 |
| unconstrained | 3 | +0.009 [+0.006, +0.012] | +0.011 [+0.008, +0.014] | +0.014 [+0.011, +0.017] | +0.014 [+0.011, +0.016] | +0.008 [+0.007, +0.010] | 0.6254 | 0.6114 |
| unconstrained | 7 | -0.030 [-0.033, -0.026] | -0.013 [-0.017, -0.010] | -0.001 [-0.004, +0.002] | +0.003 [+0.001, +0.005] | +0.003 [+0.001, +0.005] | 0.6173 | 0.6184 |
| choice_random | 3 | -0.033 [-0.036, -0.030] | -0.025 [-0.028, -0.022] | -0.016 [-0.019, -0.013] | -0.014 [-0.017, -0.012] | -0.035 [-0.037, -0.032] | 0.5951 | 0.6114 |
| choice_random | 7 | -0.048 [-0.052, -0.045] | -0.029 [-0.032, -0.026] | -0.014 [-0.017, -0.012] | -0.012 [-0.014, -0.009] | -0.023 [-0.025, -0.020] | 0.6041 | 0.6184 |

Variant minus baseline in the J-E contrast (paired seeds, DiD), and in joint / experiential levels:

| variant | K | DiD J-E T=5 | DiD J-E T=10 | DiD J-E T=50 | joint T=50 | experiential T=50 |
|---|---|---|---|---|---|---|
| rep_first | 3 | +0.004 [+0.000, +0.007] | +0.001 [-0.002, +0.004] | -0.000 [-0.004, +0.003] | -0.000 [-0.004, +0.003] | +0.000 [+0.000, +0.000] |
| rep_first | 7 | +0.000 [-0.003, +0.003] | -0.000 [-0.003, +0.003] | -0.002 [-0.005, +0.002] | -0.002 [-0.005, +0.002] | +0.000 [+0.000, +0.000] |
| rep_spread | 3 | -0.003 [-0.006, +0.001] | -0.002 [-0.005, +0.001] | -0.003 [-0.006, +0.001] | -0.003 [-0.006, +0.001] | +0.000 [+0.000, +0.000] |
| rep_spread | 7 | +0.001 [-0.002, +0.004] | -0.000 [-0.003, +0.003] | -0.000 [-0.004, +0.003] | -0.000 [-0.004, +0.003] | +0.000 [+0.000, +0.000] |
| tie_high | 3 | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] |
| tie_high | 7 | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] | +0.000 [+0.000, +0.000] |
| order_asc | 3 | +0.007 [+0.004, +0.010] | +0.009 [+0.007, +0.012] | -0.002 [-0.004, +0.000] | +0.000 [-0.001, +0.001] | +0.002 [-0.000, +0.004] |
| order_asc | 7 | +0.004 [+0.001, +0.007] | +0.004 [+0.002, +0.007] | +0.001 [-0.001, +0.004] | -0.000 [-0.002, +0.001] | -0.002 [-0.004, -0.000] |
| tick1_trial | 3 | +0.012 [+0.011, +0.014] | +0.005 [+0.004, +0.006] | +0.000 [-0.001, +0.001] | +0.000 [-0.001, +0.001] | +0.000 [+0.000, +0.000] |
| tick1_trial | 7 | +0.012 [+0.010, +0.014] | +0.004 [+0.002, +0.005] | -0.000 [-0.002, +0.001] | -0.000 [-0.002, +0.001] | +0.000 [+0.000, +0.000] |
| unconstrained | 3 | -0.013 [-0.015, -0.011] | -0.014 [-0.016, -0.012] | +0.004 [+0.002, +0.006] | +0.004 [+0.002, +0.006] | +0.000 [+0.000, +0.000] |
| unconstrained | 7 | -0.004 [-0.006, -0.002] | -0.004 [-0.006, -0.002] | +0.007 [+0.005, +0.008] | +0.007 [+0.005, +0.008] | +0.000 [+0.000, +0.000] |
| choice_random | 3 | -0.043 [-0.046, -0.040] | -0.042 [-0.045, -0.039] | -0.039 [-0.042, -0.036] | -0.039 [-0.042, -0.036] | +0.000 [+0.000, +0.000] |
| choice_random | 7 | -0.018 [-0.020, -0.015] | -0.019 [-0.021, -0.016] | -0.019 [-0.022, -0.017] | -0.019 [-0.022, -0.017] | +0.000 [+0.000, +0.000] |

### Study `aspiration`

<!-- study aspiration; 200 seeds 101..300; cells 24 -->
Mean at T=100: performance, search attempts per run, firms at a local optimum (of 50), distinct forms.

| cell | perf T=10 | perf T=100 | attempts T=100 | optima T=100 | distinct T=100 |
|---|---|---|---|---|---|
| baseline|w0|b1000000|a0 | 0.5708 | 0.5708 | 224 | 7.71 | 47.61 |
| baseline|w500000|b1000000|a0 | 0.6165 | 0.6872 | 1778 | 41.82 | 26.51 |
| init_zero|w0|b1000000|a0 | 0.5002 | 0.5002 | 0 | 1.76 | 48.86 |
| init_zero|w500000|b1000000|a0 | 0.5133 | 0.6881 | 1388 | 41.20 | 26.38 |
| init_mean|w0|b1000000|a0 | 0.5616 | 0.5616 | 35 | 2.97 | 47.66 |
| init_mean|w500000|b1000000|a0 | 0.6068 | 0.6873 | 1729 | 41.13 | 26.70 |
| init_max|w0|b1000000|a0 | 0.6613 | 0.6613 | 1102 | 26.05 | 38.01 |
| init_max|w500000|b1000000|a0 | 0.6749 | 0.6875 | 2152 | 42.05 | 26.48 |
| tie_above|w0|b1000000|a0 | 0.5002 | 0.5002 | 0 | 1.76 | 48.86 |
| tie_above|w500000|b1000000|a0 | 0.5931 | 0.6875 | 1651 | 40.93 | 26.50 |
| social_sequential|w0|b1000000|a0 | 0.5708 | 0.5708 | 224 | 7.71 | 47.61 |
| social_sequential|w500000|b1000000|a0 | 0.6189 | 0.6868 | 1811 | 41.62 | 26.60 |
| step|w0|b1000000|a100000 | 0.6101 | 0.6926 | 698 | 49.47 | 23.23 |
| step|w500000|b1000000|a100000 | 0.6405 | 0.6934 | 2290 | 49.98 | 22.89 |
| step|w0|b1000000|a500000 | 0.6822 | 0.6939 | 2611 | 50.00 | 22.91 |
| step|w500000|b1000000|a500000 | 0.6853 | 0.6938 | 3544 | 50.00 | 22.91 |
| step|w0|b1000000|a1000000 | 0.6933 | 0.6934 | 5000 | 50.00 | 22.94 |
| step|w500000|b1000000|a1000000 | 0.6933 | 0.6934 | 5000 | 50.00 | 22.94 |
| step|w0|b500000|a0 | 0.5705 | 0.5706 | 136 | 7.62 | 47.77 |
| step|w500000|b500000|a0 | 0.5946 | 0.6867 | 890 | 41.01 | 26.84 |
| step|w0|b100000|a0 | 0.5462 | 0.5704 | 66 | 7.83 | 47.59 |
| step|w500000|b100000|a0 | 0.5371 | 0.6766 | 192 | 33.43 | 32.02 |
| step|w0|b500000|a50000 | 0.5892 | 0.6805 | 370 | 42.26 | 29.05 |
| step|w500000|b500000|a50000 | 0.6084 | 0.6931 | 1129 | 49.70 | 23.18 |

Headline contrast: social weight 0.5 minus 0 (above_ppm = 0), paired seeds, under each variant; and the variant's DiD vs baseline:

| variant | outcome | social effect | DiD vs baseline |
|---|---|---|---|
| baseline | perf T=100 | +0.1164 [+0.1140, +0.1187] |  |
| baseline | searches T=100 | +1553 [+1520, +1589] |  |
| baseline | opt T=100 | +34.11 [+33.46, +34.76] |  |
| init_zero | perf T=100 | +0.1879 [+0.1851, +0.1907] | +0.0716 [+0.0697, +0.0734] |
| init_zero | searches T=100 | +1388 [+1361, +1414] | -166 [-198, -133] |
| init_zero | opt T=100 | +39.44 [+38.75, +40.09] | +5.33 [+4.60, +6.03] |
| init_mean | perf T=100 | +0.1257 [+0.1231, +0.1283] | +0.0093 [+0.0076, +0.0110] |
| init_mean | searches T=100 | +1694 [+1661, +1726] | +140 [+109, +172] |
| init_mean | opt T=100 | +38.16 [+37.45, +38.87] | +4.05 [+3.41, +4.63] |
| init_max | perf T=100 | +0.0262 [+0.0244, +0.0282] | -0.0901 [-0.0925, -0.0878] |
| init_max | searches T=100 | +1050 [+968, +1132] | -503 [-581, -427] |
| init_max | opt T=100 | +16.00 [+14.94, +17.07] | -18.11 [-19.09, -17.12] |
| tie_above | perf T=100 | +0.1873 [+0.1846, +0.1901] | +0.0709 [+0.0693, +0.0726] |
| tie_above | searches T=100 | +1651 [+1618, +1684] | +98 [+63, +133] |
| tie_above | opt T=100 | +39.17 [+38.52, +39.84] | +5.06 [+4.41, +5.72] |
| social_sequential | perf T=100 | +0.1160 [+0.1137, +0.1182] | -0.0004 [-0.0013, +0.0005] |
| social_sequential | searches T=100 | +1586 [+1552, +1622] | +33 [+11, +55] |
| social_sequential | opt T=100 | +33.91 [+33.23, +34.59] | -0.20 [-0.65, +0.23] |

Each variant minus baseline (same w, above = 0), paired seeds:

| variant | w | perf T=10 | perf T=100 | attempts T=100 | optima T=100 |
|---|---|---|---|---|---|
| init_zero | 0 | -0.0706 [-0.0717, -0.0695] | -0.0706 [-0.0717, -0.0695] | -224 [-242, -206] | -5.95 [-6.29, -5.59] |
| init_zero | 500000 | -0.1032 [-0.1047, -0.1017] | +0.0009 [-0.0006, +0.0025] | -390 [-418, -362] | -0.62 [-1.28, +0.00] |
| init_mean | 0 | -0.0092 [-0.0105, -0.0080] | -0.0092 [-0.0105, -0.0080] | -189 [-206, -171] | -4.74 [-5.07, -4.39] |
| init_mean | 500000 | -0.0097 [-0.0110, -0.0084] | +0.0001 [-0.0011, +0.0013] | -49 [-74, -24] | -0.69 [-1.25, -0.17] |
| init_max | 0 | +0.0905 [+0.0884, +0.0926] | +0.0905 [+0.0884, +0.0926] | +877 [+796, +961] | +18.34 [+17.39, +19.27] |
| init_max | 500000 | +0.0583 [+0.0566, +0.0601] | +0.0003 [-0.0008, +0.0014] | +374 [+341, +408] | +0.23 [-0.30, +0.73] |
| tie_above | 0 | -0.0706 [-0.0717, -0.0695] | -0.0706 [-0.0717, -0.0695] | -224 [-242, -206] | -5.95 [-6.29, -5.59] |
| tie_above | 500000 | -0.0234 [-0.0248, -0.0220] | +0.0003 [-0.0011, +0.0016] | -126 [-157, -97] | -0.89 [-1.47, -0.34] |
| social_sequential | 0 | +0.0000 [+0.0000, +0.0000] | +0.0000 [+0.0000, +0.0000] | +0 [+0, +0] | +0.00 [+0.00, +0.00] |
| social_sequential | 500000 | +0.0024 [+0.0018, +0.0029] | -0.0004 [-0.0013, +0.0005] | +33 [+11, +55] | -0.20 [-0.65, +0.23] |

Step-probability sweep relative to always-search (b=1e6, a=1e6), same w, paired seeds [bootstrap 95%]:

| w | below_ppm | above_ppm | perf T=100 minus always | attempts fraction of always | optima T=100 minus always |
|---|---|---|---|---|---|
| 0 | 1000000 | 100000 | -0.0007 [-0.0018, +0.0003] | 0.140 | -0.54 [-0.64, -0.44] |
| 0 | 1000000 | 500000 | +0.0005 [-0.0002, +0.0012] | 0.522 | +0.00 [+0.00, +0.00] |
| 0 | 1000000 | 1000000 | +0.0000 [+0.0000, +0.0000] | 1.000 | +0.00 [+0.00, +0.00] |
| 0 | 500000 | 0 | -0.1228 [-0.1251, -0.1205] | 0.027 | -42.38 [-42.76, -41.99] |
| 0 | 100000 | 0 | -0.1230 [-0.1253, -0.1206] | 0.013 | -42.17 [-42.58, -41.77] |
| 0 | 500000 | 50000 | -0.0129 [-0.0141, -0.0117] | 0.074 | -7.74 [-8.12, -7.38] |
| 500000 | 1000000 | 100000 | +0.0001 [-0.0009, +0.0010] | 0.458 | -0.01 [-0.04, +0.00] |
| 500000 | 1000000 | 500000 | +0.0005 [-0.0002, +0.0012] | 0.709 | +0.00 [+0.00, +0.00] |
| 500000 | 1000000 | 1000000 | +0.0000 [+0.0000, +0.0000] | 1.000 | +0.00 [+0.00, +0.00] |
| 500000 | 500000 | 0 | -0.0067 [-0.0080, -0.0054] | 0.178 | -8.99 [-9.64, -8.34] |
| 500000 | 100000 | 0 | -0.0167 [-0.0182, -0.0152] | 0.038 | -16.57 [-17.25, -15.90] |
| 500000 | 500000 | 50000 | -0.0003 [-0.0012, +0.0007] | 0.226 | -0.29 [-0.39, -0.21] |

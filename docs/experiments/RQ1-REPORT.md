# RQ1 report: what changes evolved dependence in this model?

2026-12-01, updated 2027-01-01 (second round, DR-025 and DR-026). **Provisional:** the code and its tests have one author. An independent review and bug sweep have since run (`../BUG-SWEEP.md`); the second round below follows from them. Every statement is about this model with these numbers. None is a
claim about organisms or organizations, and nothing here is claimed to be new.

## Design

- Question: do spatial locality, recycling of the dead, release by the living and selection change evolved
  dependence between entities?
- Two worlds: `blackqueen` (A to B and C, B to E, C to F; division needs E and F) and `blackqueen-symmetric`
  (A to B, C and E; division needs E, B and C). B and C leak from the reaction that makes them.
- Five arms: intact; N1a (leaked and secreted matter is destroyed); N1b (matter of the dead is destroyed);
  N2 (well mixed); N3 (random birth and death, no starvation).
- 30 seeds (1001 to 1030) per arm, 10,000 ticks. A run's value is the mean over its last 8 windows of 20 ticks.
- Hypotheses, thresholds and tests were frozen in commit 2c0cd7d (`experiments/rq1-*.toml` and
  `.frozen.json`) before any of these seeds ran: two-sided randomization tests (100,000 resamples), Holm
  adjustment within a world, alpha 0.025 per world, 95% bootstrap intervals.

| | Question | Measure and contrast | Smallest effect |
|---|---|---|---|
| H1 | Does locality matter for complementary types? | `complementary`, intact minus N2 | 0.25 |
| H2 | Are mutual partners found together? | `reciprocal_excess`, intact against 0 | 0.02 |
| H3 | Does selection change capability loss? | `lacking_leaked`, intact minus N3 | 0.05 |
| H4 | Does recycling change dependence? | `dependent_fraction_leaked`, intact minus N1b | 0.1 |
| H5 | Does living release change dependence? | `dependent_fraction_leaked`, intact minus N1a | 0.1 |

**"Dependent" is read from genes:** an entity needs or uses a product, carries its uptake gene and cannot
build it. It is not observed consumption. "Leaked" restricts *which products* count (B and C), **not where
the supply came from**: in N1a a dependant can still be fed by the dead.

## Verdicts

| | blackqueen | symmetric |
|---|---|---|
| H1 | inconclusive: the outcome does not vary (0 in every run) | **supported**, +0.77 [0.61, 0.90] |
| H2 | smaller than the threshold, -0.0013 | **supported**, -0.15 [-0.16, -0.15] |
| H3 | **supported**, -0.26 [-0.31, -0.23] | **supported**, +0.21 [0.20, 0.22] |
| H4 | inconclusive, -0.0995 [-0.125, -0.073] | **supported**, +0.73 [0.72, 0.74] |
| H5 | **supported**, +0.106 [0.079, 0.133] | smaller than the threshold, +0.002 [-0.004, 0.008] |

"Supported" means a difference of at least the declared size, in either direction. No test compares the two
worlds, so differences between them are descriptive.

## Findings, with other explanations

**H1. Complementary types and locality.** In the symmetric world they were present in 30 of 30 intact runs
and in 7 of 30 well-mixed runs, wholly or in part. In the Black Queen world they never occurred in any arm.
- Confound: N2 changes more than locality. Its population is 66% larger (19,154 against 11,560).
- The measure shows that the two types coexist, not that they exchange anything.

**H2. Where partners are.** In the symmetric world mutual partners share a site less often than under
shuffled positions. N2 sits at zero. In the Black Queen world the departure is negligible.
- Offspring settling beside similar relatives could produce this. That was not tested.
- With H1: coexistence under locality is not explained by partners being next to each other on one site.
  Exchange between neighbouring sites was not measured.

**H3. Capability loss.** The sign differs. Symmetric: more entities lack a leaked product's pathway than
under random birth and death (0.97 against 0.76), the direction a Black Queen account predicts. Black Queen:
fewer (0.59 against 0.86), so selection keeps the capability.
- A possible reason for the Black Queen sign, untested: B and C are the only routes to E and F, which
  division needs, so losing them is costly unless someone else supplies them.
- N3 matched population size well but turnover less well: deaths were 12% fewer than intact in the Black
  Queen world (684,483 against 779,881) and 3% fewer in the symmetric one. Fewer births also means fewer
  mutations. Age structure and crowding were not matched.

**H4. Recycling.** In the symmetric world removing it drops dependence from 0.96 to 0.23, and lack of a
pathway from 0.97 to 0.26. In the Black Queen world removing it *raises* leaked dependence (0.12 to 0.22),
by an amount that falls just under the threshold with an interval spanning it.
- N1b removes matter from the world, and it also empties the sites of end products (E: about 0 against
  hundreds of thousands of units). Supply from the dead, scarcity and end-product accumulation are not
  separated.
- In the Black Queen world dependence on *any* product is 0.58 intact against 0.22 under N1b, so with
  recycling much dependence is on products that the living do not leak (descriptive).

**H5. Release by the living.** Removing it barely moves the symmetric world. In the Black Queen world leaked
dependence falls from 0.12 to 0.02; the estimate is just over the threshold and its interval reaches below.
- N1a also removes matter. Both removals together (N1a with N1b) were not run, so whether the two supply
  routes substitute for each other is open.

**H4 and H5 in the Black Queen world are borderline on opposite sides of 0.1.** Their verdicts differ far
more than their evidence does.

## Sensitivity (descriptive, 3 seeds per cell, no tests)

Leak {100k, 400k ppm} x end-product decay divisor {5, 20} x building material spent {30, 90}. The registered
values (200k, 10, 60) lie between. Full table below.

| Contrast | Black Queen | Symmetric |
|---|---|---|
| H1 | 0 in all 8 cells, both arms | intact above N2 in 8 of 8 (N2 0.00 to 0.67); see the H1 rivals below |
| H2 | negative in 8 of 8, all far under 0.02 | negative in 8 of 8, -0.12 to -0.16 |
| H4 | **sign not stable:** negative in 6, positive in 2 (-0.25 to +0.03) | positive in 8 of 8, +0.52 to +0.90 |

The "8 of 8" counts overstate independence: in the N1b arm the decay divisor had no effect, so those cells are not independent replicates of one another. H3 and H5 were **not** covered (no N3 or N1a arm). Gene cost, movement, inflow, yield, mutation rates, site
capacity, world size and run length were not varied in the registered design.

## What this cannot establish

- Nothing about synergy, groups, individuality or organization. Group detectors failed their construct check
  (`CONSTRUCT-CHECK.md`), so the planned hypothesis about coalition persistence was replaced by H2.
- Who fed whom: flux measures were switched off (`max_flux_pairs = 0`), and no counterfactual forks ran.
- Equilibrium or dynamics: only ticks 9,840 to 10,000 enter each run's value.
- **One measure was fixed by construction in one arm:** in the symmetric N3 arm, dependence on B and C is 0
  because only division needs them and N3 replaces division. No test uses it (H3 uses `lacking_leaked`,
  which does not depend on need). Analysis code now reports it as missing, but the data files here predate
  that change and still show 0 for that arm (`dependent_fraction_leaked`, `complementary`); do not read them.

## Containment (RQ1b, exploratory, seeds 1 to 10, ticks 840 to 1,000; superseded by the second round)

The measure is the share of fitness variance lying between host units, minus its chance expectation.

- Intact +0.18 (0.14 to 0.23); random re-assignment of guests at division +0.19 (0.11 to 0.23): inheritance of
  guests made no visible difference here. **Withdrawn:** the random control could place guests on the daughter and on their own host, so it was not a fair control. See the corrected test below.
- Without sharing -0.06, but with about 20 times as many contained entities, so the arms differ in more than
  sharing.
- A guest that trades only with its host has its fate tied to the host's by rule, which could produce a
  positive excess with no evolved organization. This supports no claim.

## Second round (registered 2027-01-01, DR-025 and DR-026)

The first registered containment (RQ1b) and synergy (RQ1c) tests are **withdrawn** as tests. Their random-partition control was faulty, and synergy was measured at a single 100-tick horizon without control pairs. Data are kept in `data/rq1b-containment-withdrawn-*` and `data/rq1c-synergy-withdrawn-*`. The corrected designs ran on fresh seeds from a frozen binary snapshot; all runs finished, none failed. Data: `data/rq1b2-*`, `rq1c2-*`, `rq1d-*`, `rq1e-*`.

**"Supported" means only that the effect is non-zero and larger than the threshold. It carries no direction. Read the sign.**

| Test | Estimate (95% interval) | Verdict |
|---|---|---|
| RQ1b2 H1 between-host excess vs 0 (30 seeds) | +0.172 (0.162 to 0.182) | supported; near-guaranteed by the rules, a mechanism check |
| RQ1b2 H2 inheritance of guests | -0.014 (-0.030 to +0.002) | smaller than the threshold |
| RQ1b2 H3 sharing | +0.235 (0.225 to 0.245) | supported; confounded, the no-sharing arm holds about 20 times as many guests |
| RQ1c2 S1 synergy excess, 100 ticks (20 seeds, symmetric) | +2.4 (1.4 to 3.6) | smaller than the threshold |
| RQ1c2 S1 at 400 ticks | +196 (174 to 220) | supported, **by construction** |
| RQ1c2 S1 at 1,000 ticks | +2,160 (1,980 to 2,340) | supported, **by construction** |
| RQ1c2 S2 recycling (intact vs N1b, 400 ticks) | +92 (67 to 119) | supported |
| RQ1c2 S3 living release (intact vs N1a, 400 ticks) | +50 (18 to 82) | supported |

- **S1 is expected by construction:** only reciprocal pairs can supply each other, so a positive excess over control pairs shows the measure works. It is not evidence of emergent synergy. The first attempt's -3.6 was a single-horizon artefact of competition and is gone.
- **Hoarding (RQ1d, storage capped at 240, 10,000 ticks, 20 seeds per world):**

| World | H3 capability loss | H4 recycling | H5 living release |
|---|---|---|---|
| Black Queen | **-0.509** (-0.539 to -0.480), supported | -0.124, supported | +0.117, supported |
| Symmetric | +0.238 (0.226 to 0.250), supported | +0.0145, smaller than the threshold | +0.0002, smaller than the threshold |

  Capping did not remove the symmetric capability-loss gap, so hoarding alone does not explain it. In the Black Queen world the H3 sign is negative, the opposite of the symmetric world. Two worlds, two directions: no general claim follows.
- **Run length (RQ1e, 40,000 ticks, 12 seeds per world, H3 only):** Black Queen -0.389 (supported); symmetric **+0.005** (0.002 to 0.009), smaller than the threshold. The symmetric gap of about +0.2 at 10,000 ticks is gone at 40,000. The RQ1 symmetric H3 result is a transient tied to run length, not a stable outcome. This confirms the review's suspicion, from registered data.
- **Rival explanations still open for RQ1 H1 (symmetric):** drift alone may reach it, and the well-mixed null N2 changes population density, so intact-vs-N2 is not matched on density. Intact entities also hold about 1,660 of B and 1,677 of C against a division threshold of 120, an undisclosed driver that RQ1d partly addresses.
- **Caveats:** RQ1d and RQ1e use different worlds, run lengths and N3 rates from RQ1, so they are compared descriptively, not tested against it. Nothing here establishes groups, coalitions or organization: no mechanism lets partnerships form (the review's main gap).

## Prior work (abstracts only)

- [Wang et al. 2021](https://pmc.ncbi.nlm.nih.gov/articles/PMC8115099): interdependence from random function
  loss in an individual-based model with shared resources.
- [Meijer et al. 2020](https://pmc.ncbi.nlm.nih.gov/articles/PMC7391776): whether cross-feeding evolves
  differed between identical starting communities.
- [Pande et al. 2016](https://pmc.ncbi.nlm.nih.gov/articles/PMC5029186) and
  [Germerodt et al. 2016](https://pmc.ncbi.nlm.nih.gov/articles/PMC4912067) link spatial structure to stable
  cross-feeding.

The search did not cover recycling of the dead as a supply route.

## Reproducibility

- Runs used a snapshot binary and analysis built from commit 2c0cd7d; each `experiment.json` records the spec
  and analysis hashes.
- A fresh clone at that commit, rebuilt, replayed intact seed 1001 of each world from its frozen config to the
  same final state hash (`4902980f…` and `ea862f06…`), at 4 threads on the same machine. Registered runs have
  not been replayed on another platform.
- Per-run values: `data/rq1-*-summary.csv`; test output: `data/rq1-*-inference.json`. The tables below come
  from `python3 docs/experiments/rq1_tables.py`, run from the repository root.

## Next tests that could overturn these

1. N1a and N1b together, and N1a and N3 across the sensitivity cells.
2. A well-mixed null at matched population size for H1.
3. Dependence split by supply route (living or dead), which needs the flux estimator on a bounded radius.
4. A neutral null matched on turnover.

## Tables

### Tests: blackqueen

| Hypothesis | Estimate [95% interval] | Threshold | Adjusted p | Verdict |
|---|---|---|---|---|
| H1 | +0.0000 [+0.0000, +0.0000] | 0.25 | 1 | inconclusive: the outcome does not vary |
| H2 | -0.0013 [-0.0018, -0.0009] | 0.02 | 5e-05 | smaller than the threshold |
| H3 | -0.2648 [-0.3060, -0.2253] | 0.05 | 5e-05 | supported |
| H4 | -0.0995 [-0.1249, -0.0727] | 0.1 | 5e-05 | inconclusive |
| H5 | +0.1056 [+0.0792, +0.1328] | 0.1 | 5e-05 | supported |

### Distributions: blackqueen

Median (min to max); mean. 30 seeds unless stated.

| Measure | intact | N1a | N1b | N2 | N3 |
|---|---|---|---|---|---|
| population | 11059 (10700 to 11215); mean 11031 | 10608 (10294 to 10869); mean 10612 | 10640 (10473 to 10836); mean 10638 | 14680 (11642 to 15672); mean 14313 | 11095 (11018 to 11175); mean 11096 |
| births | 798532 (714809 to 832968); mean 790111 | 807436 (735305 to 983442); mean 813126 | 868734 (854811 to 883533); mean 868234 | 1168980 (1068348 to 1277823); mean 1176378 | 694825 (693285 to 695871); mean 694776 |
| deaths | 788331 (704797 to 822818); mean 779881 | 797724 (725333 to 973648); mean 803304 | 859040 (844905 to 873901); mean 858397 | 1155178 (1056189 to 1263521); mean 1162876 | 684596 (682947 to 685551); mean 684483 |
| complementary | 0.000 (0.000 to 0.000); mean 0.000 | 0.000 (0.000 to 0.000); mean 0.000 | 0.000 (0.000 to 0.000); mean 0.000 | 0.000 (0.000 to 0.000); mean 0.000 | 0.000 (0.000 to 0.000); mean 0.000 |
| reciprocal_excess | -0.001 (-0.005 to 0.001); mean -0.001 | 0.000 (0.000 to 0.000); mean 0.000; n=28 | -0.002 (-0.004 to -0.000); mean -0.002 | 0.000 (-0.001 to 0.002); mean 0.000 | -0.013 (-0.026 to -0.004); mean -0.013 |
| lacking_leaked | 0.610 (0.365 to 0.774); mean 0.594 | 0.679 (0.015 to 0.752); mean 0.644 | 0.244 (0.207 to 0.271); mean 0.243 | 0.784 (0.706 to 0.855); mean 0.781 | 0.862 (0.824 to 0.890); mean 0.859 |
| dependent_fraction_leaked | 0.123 (0.023 to 0.313); mean 0.124 | 0.015 (0.000 to 0.072); mean 0.019 | 0.224 (0.187 to 0.249); mean 0.224 | 0.114 (0.003 to 0.656); mean 0.158 | 0.341 (0.292 to 0.391); mean 0.339 |
| dependent_fraction | 0.598 (0.352 to 0.766); mean 0.581 | 0.668 (0.000 to 0.739); mean 0.632 | 0.224 (0.187 to 0.249); mean 0.224 | 0.770 (0.694 to 0.848); mean 0.769 | 0.345 (0.292 to 0.402); mean 0.345 |
| site_E | 329710 (174010 to 424761); mean 317592 | 257606 (157547 to 308454); mean 250035 | 0.000 (0.000 to 27.000); mean 2.933 | 58090 (44634 to 72346); mean 58037 | 191665 (140750 to 231402); mean 190327 |

### Tests: symmetric

| Hypothesis | Estimate [95% interval] | Threshold | Adjusted p | Verdict |
|---|---|---|---|---|
| H1 | +0.7708 [+0.6083, +0.9042] | 0.25 | 5e-05 | supported |
| H2 | -0.1525 [-0.1577, -0.1477] | 0.02 | 5e-05 | supported |
| H3 | +0.2133 [+0.2028, +0.2236] | 0.05 | 5e-05 | supported |
| H4 | +0.7328 [+0.7214, +0.7439] | 0.1 | 5e-05 | supported |
| H5 | +0.0019 [-0.0039, +0.0075] | 0.1 | 0.52 | smaller than the threshold |

### Distributions: symmetric

Median (min to max); mean. 30 seeds unless stated.

| Measure | intact | N1a | N1b | N2 | N3 |
|---|---|---|---|---|---|
| population | 11557 (11502 to 11620); mean 11560 | 11556 (11505 to 11625); mean 11560 | 11349 (11282 to 11434); mean 11345 | 19150 (19056 to 19259); mean 19154 | 11529 (11440 to 11573); mean 11526 |
| births | 616888 (615337 to 619687); mean 617062 | 617716 (614821 to 619840); mean 617780 | 679440 (669292 to 690328); mean 678398 | 1024036 (1020063 to 1031291); mean 1024783 | 598348 (597261 to 599668); mean 598487 |
| deaths | 606092 (604586 to 608866); mean 606301 | 606951 (604117 to 609093); mean 607027 | 668892 (658675 to 679814); mean 667851 | 1005676 (1001809 to 1012927); mean 1006421 | 587621 (586514 to 588920); mean 587759 |
| complementary | 1.000 (1.000 to 1.000); mean 1.000 | 1.000 (1.000 to 1.000); mean 1.000 | 1.000 (1.000 to 1.000); mean 1.000 | 0.000 (0.000 to 1.000); mean 0.229 | 0.000 (0.000 to 0.000); mean 0.000 |
| reciprocal_excess | -0.151 (-0.198 to -0.125); mean -0.152 | -0.147 (-0.171 to -0.125); mean -0.149 | -0.101 (-0.126 to -0.060); mean -0.096 | -0.000 (-0.001 to 0.001); mean -0.000 | none |
| lacking_leaked | 0.974 (0.947 to 0.989); mean 0.973 | 0.973 (0.946 to 0.993); mean 0.971 | 0.256 (0.193 to 0.330); mean 0.257 | 0.870 (0.809 to 0.975); mean 0.872 | 0.759 (0.721 to 0.803); mean 0.760 |
| dependent_fraction_leaked | 0.961 (0.935 to 0.977); mean 0.961 | 0.961 (0.935 to 0.982); mean 0.959 | 0.227 (0.158 to 0.302); mean 0.228 | 0.867 (0.803 to 0.971); mean 0.868 | 0.000 (0.000 to 0.000); mean 0.000 |
| dependent_fraction | 0.961 (0.935 to 0.977); mean 0.961 | 0.961 (0.936 to 0.982); mean 0.959 | 0.227 (0.158 to 0.302); mean 0.228 | 0.897 (0.832 to 0.975); mean 0.890 | 0.007 (0.000 to 0.033); mean 0.009 |
| site_E | 734052 (662734 to 801049); mean 734555 | 735772 (642644 to 807584); mean 729259 | 0.000 (0.000 to 9.000); mean 0.300 | 548912 (310408 to 623807); mean 529750 | 442456 (370204 to 501512); mean 442530 |

### Sensitivity: blackqueen

| leak ppm | decay divisor | consume | H1: complementary, intact / N2 | H2: reciprocal_excess, intact | H4: dependent (leaked), intact / N1b | intact minus N1b |
|---|---|---|---|---|---|---|
| 100000 | 5 | 30 | 0.00 / 0.00 | -0.0019 | 0.142 / 0.122 | +0.021 |
| 100000 | 5 | 90 | 0.00 / 0.00 | -0.0020 | 0.111 / 0.081 | +0.030 |
| 100000 | 20 | 30 | 0.00 / 0.00 | -0.0053 | 0.031 / 0.122 | -0.091 |
| 100000 | 20 | 90 | 0.00 / 0.00 | -0.0028 | 0.075 / 0.081 | -0.006 |
| 400000 | 5 | 30 | 0.00 / 0.00 | -0.0017 | 0.253 / 0.406 | -0.152 |
| 400000 | 5 | 90 | 0.00 / 0.00 | -0.0005 | 0.403 / 0.432 | -0.029 |
| 400000 | 20 | 30 | 0.00 / 0.00 | -0.0023 | 0.156 / 0.406 | -0.250 |
| 400000 | 20 | 90 | 0.00 / 0.00 | -0.0025 | 0.300 / 0.432 | -0.131 |

### Sensitivity: symmetric

| leak ppm | decay divisor | consume | H1: complementary, intact / N2 | H2: reciprocal_excess, intact | H4: dependent (leaked), intact / N1b | intact minus N1b |
|---|---|---|---|---|---|---|
| 100000 | 5 | 30 | 1.00 / 0.33 | -0.1637 | 0.946 / 0.078 | +0.868 |
| 100000 | 5 | 90 | 1.00 / 0.00 | -0.1519 | 0.965 / 0.078 | +0.887 |
| 100000 | 20 | 30 | 1.00 / 0.67 | -0.1575 | 0.947 / 0.078 | +0.869 |
| 100000 | 20 | 90 | 1.00 / 0.33 | -0.1328 | 0.976 / 0.078 | +0.898 |
| 400000 | 5 | 30 | 1.00 / 0.00 | -0.1537 | 0.960 / 0.406 | +0.554 |
| 400000 | 5 | 90 | 1.00 / 0.33 | -0.1214 | 0.979 / 0.462 | +0.518 |
| 400000 | 20 | 30 | 1.00 / 0.00 | -0.1581 | 0.959 / 0.406 | +0.553 |
| 400000 | 20 | 90 | 1.00 / 0.67 | -0.1258 | 0.981 / 0.462 | +0.519 |

### Containment

| Arm | contained entities | between-host share | excess over chance |
|---|---|---|---|
| intact | 91.1 (62 to 113) | 0.58 (0.536 to 0.637) | 0.18 (0.135 to 0.234) |
| no_sharing | 1.82e+03 (1.53e+03 to 2.03e+03) | 0.314 (0.306 to 0.322) | -0.0629 (-0.0681 to -0.0543) |
| random_partition | 98.8 (49 to 140) | 0.585 (0.504 to 0.623) | 0.187 (0.108 to 0.231) |

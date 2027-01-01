# Exploration log (DR-019)

Three rounds at most, seeds below 1000, no inference. Their only use is to choose a registered design,
which then runs on fresh seeds. Specifications are in `experiments/explore-*.toml`. Older results were
produced by the code at the commit named; those specifications later gained `max_flux_pairs`.

## Round 1: where does dependence evolve? (commit 4065360 to 302bc9a)

Black Queen world, leak {50k, 200k, 500k ppm} x gene cost {0, 1, 2} x walk probability {0, low, high
levels as in the spec}, 3 seeds, 5,000 ticks: 81 runs. Data: `data/explore-1.csv`.

- Complementary coexistence in 2 of 81 runs, one each in two cells, both with the highest leak.
- Mean dependent fraction was highest (0.27 to 0.29) with the highest leak, a gene cost and the most
  movement.
- With a gene cost of 1 or more and movement, up to 0.93 of entities took up an end product they did
  not make.

## Round 2: longer horizon, and a symmetric world (commit bae80f6)

2a: Black Queen world, 20,000 ticks, 3 seeds. 2b: a world with two equivalent leaky pathways,
10,000 ticks, 18 cells. The raw results were lost when the machine rebooted; they can be regenerated
from the commit. Figures below were noted at the time.

| Cell (2a) | Complementary | Dependent fraction | Share taking F without making it |
|---|---|---|---|
| leak 500k, cost 1 | 1 / 3 | 0.22 (0.11 to 0.29) | 0.30 |
| leak 800k, cost 1 | 2 / 3 | 0.12 | 0.58 |
| cost 2 cells | 0 | 0.002 | 0.94 |

2b: dependent fraction **0.000 in every cell**, while 0.37 to 0.99 of entities took up a product they
did not make.

### The fault this exposed (DR-024)

The zero in 2b was a property of the measure and the world, not a finding:

1. In the symmetric world division consumed the two intermediates directly, and "dependence" counted
   only needs met through conversions. It could not be non-zero.
2. End products were never consumed or decayed. They piled up on sites (tens to hundreds of thousands
   of units per resource), so lineages that stopped making them lived on the accumulation, and that
   was not counted as dependence.

DR-024 changed the world (division spends material; end products decay) and the definition
(dependence = needs and takes up a product it cannot build from outside supply; "leaked" dependence
restricts to products that living entities leak). **Rounds 1 and 2 are therefore not comparable with
later results** and support no claim. The construct check was repeated afterwards
(`CONSTRUCT-CHECK.md`).

## Round 3: corrected world with every null arm (commit 968e66b)

Both worlds, five arms, 5 seeds, 10,000 ticks, 50 runs, 17 minutes. Data: `data/explore-3-*.csv`.
Means over seeds (range in brackets where it matters).

| World, measure | intact | N1a no release | N1b no recycling | N2 well mixed | N3 neutral |
|---|---|---|---|---|---|
| blackqueen: entities | 11017 | 10526 | 10671 | 14132 | 10132 |
| blackqueen: complementary | 0 | 0 | 0 | 0 | 0 |
| blackqueen: dependent_fraction_leaked | 0.12 (0.08 to 0.20) | 0.04 | 0.23 | 0.17 | 0.26 |
| blackqueen: lacking_leaked | 0.61 | 0.67 | 0.25 | 0.75 | 0.92 |
| blackqueen: reciprocal_excess | -0.001 | 0 | -0.002 | 0.000 | -0.003 |
| symmetric: entities | 11570 | 11578 | 11346 | 19102 | 11532 |
| symmetric: complementary | 1.00 | 1.00 | 1.00 | 0.60 (0 to 1) | 0 |
| symmetric: dependent_fraction_leaked | 0.96 | 0.96 | 0.24 | 0.86 | 0 |
| symmetric: lacking_leaked | 0.97 | 0.97 | 0.27 | 0.87 | 0.77 |
| symmetric: reciprocal_excess | -0.14 | -0.15 | -0.10 | 0.000 | none |

What this changed in the design:

- **Recycling, not release by the living, carries most dependence in the symmetric world.** Removing
  leaks and secretion changes nothing; removing recycling drops dependence from 0.96 to 0.24. The
  earlier expectation that "dependants cannot live without transfer by construction" (the N1 sanity
  control) does not hold for either removal alone; both together were not run in this round. H4 and
  H5 were added to test this on fresh seeds.
- In the blackqueen world complementary coexistence never occurred, so H1 is expected to be
  uninformative there. It is kept so that both worlds face the same hypotheses.
- Partners are, if anything, found together *less* often than chance (symmetric intact), consistent
  with offspring settling next to like relatives. N2 sits at zero, as it should.
- The neutral null had been calibrated on 5,000-tick runs; in the blackqueen world its turnover was
  higher than the intact world's. It was recalibrated on round-3 intact seed 1 (ticks 5,000 to
  10,000): blackqueen birth 250000, death 1206 ppm; symmetric birth 500000, death 124 ppm.
- Seeds: 30 per arm. For complementary coexistence at the exploratory rates (about 1.0 against 0.6),
  a two-sided exact test at 0.005 has roughly 0.95 power with 30 seeds and 0.6 with 20. The N2 rate
  rests on 5 runs, so this is a rough guide.
- In the well-mixed world the who-fed-whom graph was too large to build and its measures are blank.

Nothing here is a result. The registered design is in `experiments/rq1-*.toml`.

## RQ1c round (DR-025, 2027-01-01): synergy, who-fed-whom, groups

One round for a new question, seeds 1 to 5, both worlds, arms intact, N1a, N1b, N3, 10,000 ticks, 20 forked pairs of 100 ticks.
Data: `data/rq1c-explore-*.csv`. Means over seeds.

- Black Queen world: 0.4 of 20 requested pairs existed in intact and 1.8 under N1b. Synergy is not measurable there.
- Symmetric world: synergy intact -5.4, N1a -2.4, N1b +6.7; N3 had no pairs.
- `cross_supply_share` was 0.56 to 0.88 in every arm, neutral included: it does not discriminate.
- Detected groups (mutual_fraction against its shuffled value): 0.27 vs 0.20 and 0.07 vs 0.07 (intact): still near the null.

Consequence: synergy registered for the symmetric world only (`rq1c-synergy.toml`); groups measured through containment
(`rq1b-containment.toml`); who-fed-whom descriptive. A later review found the first synergy design flawed (see RQ1-REPORT).

## Bonds (DR-027, 2027-01-01): do partnerships do anything yet?

One round for a new question: `configs/bonds.toml`, seeds 1 to 5, 3,000 ticks, ten windows over ticks 2,000 to 3,000. The settings of
`bond.pair` were fixed before the first run and not changed. Specification: `experiments/bonds-explore.toml`. Data:
`data/bonds-explore-summary.csv`. Means over seeds (range).

| Measure | intact | random_bonding | no_bond_sharing |
|---|---|---|---|
| Entities bonded | 0.12 (0.09 to 0.14) | 0.79 (0.79 to 0.79) | 0.10 (0.08 to 0.12) |
| Lifetime of ended bonds, ticks | 51.3 (50.9 to 51.9) | 49.1 (48.9 to 49.4) | 51.7 (50.7 to 52.3) |
| Partners complementary | 0.105 (0.094 to 0.116) | 0.134 (0.125 to 0.144) | 0.109 (0.098 to 0.132) |
| Same, among all pairs on a site | 0.186 (0.166 to 0.201) | 0.161 (0.152 to 0.173) | 0.186 (0.177 to 0.199) |
| Entities at the end | 5152 (5104 to 5177) | 5492 (5438 to 5567) | 5160 (5132 to 5196) |

- **No visible effect of sharing.** Intact and no_bond_sharing overlap on every measure above.
- **Bonds last as long as the settings say.** Breaking (0.01) plus the random death of either partner (0.005 each) gives about 50 ticks.
- **Partners are complementary less often than chance,** in every arm. That fits tags and co-residence pairing relatives, but
  this was not tested. Sharing is not the cause, since the arm without it shows the same.
- Bind genes became rarer over the run in the intact and no_bond_sharing arms (1,785 and 1,903 left at tick 3,000, against 4,110 under random
  bonding). Why is not known. Bonded fractions may therefore still have been falling.
- The random arm differs in the number of bonds as well as in who bonds, so its larger population cannot be put down to either.

Nothing here is a result, and nothing was registered. Five seeds and one setting cannot rule out an effect elsewhere.

## Bond positive control (2027-01-01, exploratory, seeds 1 to 5, 3,000 ticks)

**Question:** can bond sharing matter at all? `configs/bonds-control.toml` has two fixed specialists (X builds B and not C, Y builds C and not B), no leak, no mutation. Prediction, written before the run: with no other route for the missing product, intact survives and `no_bond_sharing` does not. Spec `experiments/bonds-control-explore.toml`; data `data/bonds-control-explore-summary.csv`.

**First attempt failed to isolate the bond** (deaths recycled): intact 5,542 vs no sharing 5,554 entities. The dead returned their hoarded B and C to the site, which supplied the other type. The control was changed (recycling off, so dead stocks leave the system), not the mechanism. This was a fix to the control's design after seeing it did not control, not tuning toward a result; recorded here so it is not read as a clean first pass.

**Second attempt:** intact 4,541 to 4,637 entities (all 5 seeds); `no_bond_sharing` **0 entities in all 5 seeds** (extinct); `random_bonding` equals intact (tags are identical in this world, so ignoring them changes nothing). Bonded fraction about 0.78.

**Reading:** the bond and its measures can matter when the bond is the only supply route. This is true by construction and only shows the instrument works. It also explains the null in `bonds.toml`: there B and C reach a partner through the site (leak) and through recycled dead, so sharing through a bond is redundant. Whether bonds pay where such routes exist is the open question. Not registered.

## Bond cost and leak (after RQ2, exploratory, seeds 1 to 4, 3,000 ticks)

Question: does evolved bonding or population rise when the other supply route is removed (`leak_ppm` 0)? Spec `experiments/bonds-cost-explore.toml`, data `data/bonds-cost-explore-summary.csv`. Nothing is registered.

Entities and bonded share at the last tick, mean of 4 seeds: leak 0: intact 5,154 (7.0%), no bond sharing 5,162 (5.9%), random bonding 5,516 (79%); leak 200,000: 5,164 (8.3%), 5,167 (6.4%), 5,506 (78%). Removing leakage changed nothing visible, and sharing still made no difference (recycling still carries B and C). Random bonding again ends about 350 entities higher.

Read from the RQ2 series (not this sweep): the bonded share falls steadily over a run (54% at tick 500, 0.9% at 6,000). The 3,000-tick shares here are therefore a point on a decline, not a steady state.

A first version of this sweep also swept `share_ppm` and gave identical hashes for the intact and no-sharing arms: the sweep overwrote the null's zero. `spec.expand` now refuses a sweep whose path an arm transform changes (test `test_a_sweep_may_not_overwrite_what_an_arm_transform_sets`). All existing specs still expand, none of them was affected.
